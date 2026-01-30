from fastapi import FastAPI, HTTPException
import mt5linux
import logging

app = FastAPI()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.get("/")
def read_root():
    try:
        mt5 = mt5linux.MetaTrader5(host='mt5', port=8001)

        if hasattr(mt5, '_MetaTrader5__conn'):
            mt5._MetaTrader5__conn._config['sync_request_timeout'] = 60

        logger.info("Attempting to initialize MT5 connection...")

        if not mt5.initialize():
            error_info = mt5.last_error()
            logger.error(f"Failed to initialize MT5: {error_info}")
            return {
                "error": "Failed to initialize MT5 connection",
                "details": str(error_info)
            }

        total_symbols = mt5.symbols_total()
        mt5.shutdown()

        return {
            "message": "MT5 connected successfully",
            "total_symbols": total_symbols
        }
    except Exception as e:
        logger.error(f"Exception during MT5 connection: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Add more endpoints as needed, e.g., for login, trading operations, etc.
# For example:
@app.get("/account_info")
def get_account_info(login: int, password: str, server: str):
    mt5 = mt5linux.MetaTrader5(host='mt5', port=8001)
    if not mt5.initialize(login=login, password=password, server=server):
        return {"error": "Failed to login to MT5 account"}

    account_info = mt5.account_info()
    mt5.shutdown()

    if account_info is None:
        return {"error": "Failed to get account info"}

    return {
        "login": account_info.login,
        "name": account_info.name,
        "server": account_info.server,
        "balance": account_info.balance,
        "equity": account_info.equity
    }


