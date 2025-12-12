"""
Currency API module for fetching exchange rates
"""

import aiohttp
import logging
from typing import Dict, Optional
from config import CURRENCY_API_URL

logger = logging.getLogger(__name__)


class CurrencyAPI:
    """Currency exchange rate API handler"""
    
    # Base currency is UZS (Uzbekistani Som)
    BASE_CURRENCY = 'UZS'
    
    # Fallback rates (approximate, should be updated regularly)
    FALLBACK_RATES = {
        'USD': 12500.0,
        'EUR': 13500.0,
        'RUB': 140.0,
        'KZT': 28.0,
    }
    
    def __init__(self):
        # O'zbekiston Markaziy Banki API (primary)
        self.cbu_api_url = CURRENCY_API_URL
        # Fallback APIs
        self.exchangerate_api_url = "https://api.exchangerate-api.com/v4/latest/USD"
        self.cbr_url = "https://www.cbr-xml-daily.ru/daily_json.js"  # For RUB rates
    
    async def get_rates(self) -> Optional[Dict[str, float]]:
        """
        Fetch current exchange rates
        Returns dict with rates relative to UZS
        """
        # Try O'zbekiston Markaziy Banki API first
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.cbu_api_url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        data = await response.json()
                        # CBU API returns array of currency objects
                        result = {}
                        for item in data:
                            ccy = item.get('Ccy', '')
                            rate = item.get('Rate', 0)
                            if ccy == 'USD':
                                result['USD'] = float(rate)
                            elif ccy == 'EUR':
                                result['EUR'] = float(rate)
                            elif ccy == 'RUB':
                                result['RUB'] = float(rate)
                            elif ccy == 'KZT':
                                result['KZT'] = float(rate)
                        
                        # If we got all required rates, return them
                        if all(key in result for key in ['USD', 'EUR', 'RUB', 'KZT']):
                            logger.info("Rates fetched successfully from CBU API")
                            return result
        except Exception as e:
            logger.warning(f"Error fetching rates from CBU API: {e}, trying fallback")
        
        # Fallback to exchangerate-api.com
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.exchangerate_api_url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        data = await response.json()
                        rates = data.get('rates', {})
                        
                        # Convert to UZS-based rates
                        usd_to_uzs = rates.get('UZS', self.FALLBACK_RATES.get('USD', 12500))
                        
                        result = {
                            'USD': usd_to_uzs,
                            'EUR': usd_to_uzs * rates.get('EUR', 1.08),
                            'RUB': await self._get_rub_rate(usd_to_uzs),
                            'KZT': usd_to_uzs * rates.get('KZT', 0.0022),
                        }
                        
                        logger.info("Rates fetched successfully from exchangerate-api.com")
                        return result
        except Exception as e:
            logger.warning(f"Error fetching rates from API: {e}, using fallback rates")
        
        # Return fallback rates if all APIs fail
        return self.FALLBACK_RATES.copy()
    
    async def _get_rub_rate(self, usd_to_uzs: float) -> float:
        """Get RUB rate from CBR API"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.cbr_url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        data = await response.json()
                        rub_to_usd = data.get('Valute', {}).get('USD', {}).get('Value', 100)
                        # Convert RUB to UZS: (USD/UZS) / (USD/RUB) = RUB/UZS
                        return usd_to_uzs / rub_to_usd
        except Exception as e:
            logger.warning(f"Error fetching RUB rate: {e}")
        
        # Fallback RUB rate
        return self.FALLBACK_RATES.get('RUB', 140.0)
    
    def convert(self, amount: float, from_currency: str, to_currency: str, rates: Dict[str, float]) -> Optional[float]:
        """
        Convert amount from one currency to another
        
        Args:
            amount: Amount to convert
            from_currency: Source currency code
            to_currency: Target currency code
            rates: Dictionary with rates relative to UZS
        
        Returns:
            Converted amount or None if conversion fails
        """
        try:
            # If same currency, return as is
            if from_currency == to_currency:
                return amount
            
            # All rates are relative to UZS
            # Convert to UZS first, then to target currency
            
            if from_currency == 'UZS':
                # From UZS to other currency
                to_rate = rates.get(to_currency)
                if to_rate:
                    return amount / to_rate
            elif to_currency == 'UZS':
                # From other currency to UZS
                from_rate = rates.get(from_currency)
                if from_rate:
                    return amount * from_rate
            else:
                # Between two non-UZS currencies
                # Convert to UZS first, then to target
                from_rate = rates.get(from_currency)
                to_rate = rates.get(to_currency)
                if from_rate and to_rate:
                    uzs_amount = amount * from_rate
                    return uzs_amount / to_rate
            
            return None
        except Exception as e:
            logger.error(f"Error in conversion: {e}")
            return None

