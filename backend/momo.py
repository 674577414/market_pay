"""
Payment provider stubs.

Integrate MTN MoMo / Orange APIs here. This file contains placeholder functions
and example flow. Replace with real provider SDK calls and HMAC verification as required.
"""
import os

MTN_API_KEY = os.getenv('MTN_MOMO_API_KEY')
ORANGE_API_KEY = os.getenv('ORANGE_MOMO_API_KEY')

def initiate_mtn_payment(wallet_number: str, amount: float, callback_url: str, metadata: dict = None):
    # TODO: replace with actual MTN MoMo API interaction (sandbox)
    # example return: { "status": "pending", "provider_txn_id": "mtn-12345" }
    print("MOCK initiate MTN payment:", wallet_number, amount, callback_url)
    return {"status": "pending", "provider_txn_id": f"mtn-mock-{wallet_number}-{int(amount)}"}

def verify_provider_webhook(payload: dict, provider: str, headers: dict):
    # TODO: verify HMAC signature from provider
    return True
