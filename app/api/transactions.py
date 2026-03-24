from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas import (
    InitiateTransactionRequest,
    InitiateTransactionResponse,
    AutopayExecutionRequest,
    AutopayExecutionResponse,
)
from app.db.session import get_db
from app.crud.transaction_request import create_transaction_request
from app.crud.transaction_execution import create_transaction_execution
from app.core.sqs import send_payment_event
import uuid

router = APIRouter()


@router.post("/initiate-transaction", response_model=InitiateTransactionResponse)
def initiate_transaction(req: InitiateTransactionRequest, db: Session = Depends(get_db)):
    payload = req.dict()
    # create transaction request record
    tr = create_transaction_request(db, payload)
    return InitiateTransactionResponse(request_id=tr.request_id)


@router.post("/autopay-execution", response_model=AutopayExecutionResponse)
def autopay_execution(req: AutopayExecutionRequest, db: Session = Depends(get_db)):
    payment_id = req.payment_id or str(uuid.uuid4())
    exec = create_transaction_execution(db, payment_id)
    # enqueue a simple event containing payment_id
    enq = send_payment_event(payment_id, {"txn_id": req.txn_id, "metadata": req.metadata})
    return AutopayExecutionResponse(payment_id=payment_id, enqueued=bool(enq))
