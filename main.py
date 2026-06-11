import schwab
import os 
import requests
import json
import asyncio
import time
import httpx
import pandas as pd
from datetime import date, datetime, timezone, timedelta
from zoneinfo import ZoneInfo
import pytz
from pprint import pprint
import math

from auth.client import get_client
from schwab.client import (
    Client
)
from schwab.streaming import StreamClient
from schwab.orders.equities import equity_buy_market, equity_sell_limit, equity_buy_limit
from schwab.orders.options import option_buy_to_open_market, OptionSymbol
from schwab.orders.common import (
    Duration, 
    Destination, 
    SpecialInstruction,
    EquityInstruction, 
    OptionInstruction, 
    Session, 
    one_cancels_other, 
    OrderType, 
    first_triggers_second,
    ComplexOrderStrategyType,
    OrderStrategyType,
    StopPriceLinkBasis,
    StopPriceLinkType,
    StopType,
    PriceLinkBasis,
    PriceLinkType
)
from schwab.orders.generic import OrderBuilder
from schwab.utils import Utils


async def find_target_delta_strike(client, symbol, target_delta=.20, contract_type="CALL", days_to_expiration=7):
    optionsChain = await client.get_option_chain(
        symbol=symbol,
        contract_type=contract_type,
        from_date=None,
        to_date=None,
        strike_count=100
    )
    optionsChain.raise_for_status()
    
    optionsChainData = optionsChain.json()
    
    if contract_type=="CALL":
        exp_map = optionsChainData["callExpirationMap"]
    else:
        exp_map = optionsChainData["putExpirationMap"]

    best_contract = None
    
    # Iterate through expirations
    for exp_key, strikes in exp_map.items():
                
        # Example exp_Key
        # "2026-05-30:7"
        dte = int(exp_key.split(":")[1])
        
        if dte != days_to_expiration:
            continue
        
        # iterate strikes outward
        sorted_strikes = sorted(
            strikes.keys(),
            key=lambda x: float(x)
        )
        
        for strike in sorted_strikes:
            contract = strikes[strike][0]
            
            delta = abs(contract["delta"])
            
            # First strike <= target delta
            
            if delta <= target_delta:
                
                best_contract = {
                    "strike": float(strike),
                    "delta": contract["delta"],
                    "bid": contract["bid"],
                    "ask": contract["ask"],
                    "mark": contract["mark"],
                    "symbol": contract["symbol"]
                }
                
                return best_contract
            
    return None



async def main():
    
    client = get_client()
    
    accountNumbers = await client.get_account_numbers()
    accountNumbers.raise_for_status()
    
    accountNumberDf = pd.DataFrame(accountNumbers.json())
    myAccountNumber = accountNumberDf.loc[0, "accountNumber"]
    myAccountHash = accountNumberDf.loc[0, "hashValue"]
    
    myAccountInfo = await client.get_account(myAccountHash)
    myAccountInfo.raise_for_status()
    
    spx_put_20_delta = await find_target_delta_strike(
        "$SPX",
        client,
        target_delta=.20,
        contract_type="PUT",
        days_to_expiration=1
    )
    
    print(spx_put_20_delta)
    
    
    
    return 0
    
    

# run the async program
if __name__ == "__main__":
    asyncio.run(main())