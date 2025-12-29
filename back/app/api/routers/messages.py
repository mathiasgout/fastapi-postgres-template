from app.models import Message, MessageCreate
from app.api.dependencies import get_current_account, SessionDependency
from app import crud

from fastapi import APIRouter, Depends, HTTPException


router = APIRouter(
    prefix="/messages",
    tags=["message"],
    responses={404: {"detail": "Not found"}},
)


@router.get("", response_model=list[Message])
def get_messages(session: SessionDependency, to_id: int, current_account = Depends(get_current_account)) -> list[Message]:
    messages = crud.get_messages_between_accounts(session=session, from_id=current_account.id, to_id=to_id)
    return messages


@router.post("", response_model=Message)
def create_message(session: SessionDependency, message_in: MessageCreate, current_account = Depends(get_current_account)) -> Message:
    to_user = crud.get_account_by_id(session=session, id=message_in.to_id)
    if to_user is None:
        raise HTTPException(status_code=404, detail="Recipient user not found")


    message_data = message_in.model_dump(exclude_unset=True)
    message_data['from_id'] = current_account.id
    message = Message.model_validate(message_data)
    created_message = crud.create_message(session=session, message=message)
    return created_message


@router.delete("/{message_id}", response_model=dict)
def delete_message(session: SessionDependency, message_id: int, current_account = Depends(get_current_account)) -> dict:
    message = crud.get_message_by_id(session=session, message_id=message_id)
    if message is None or message.from_id != current_account.id:
        raise HTTPException(status_code=404, detail="Message not found")
    
    success = crud.delete_message(session=session, message_id=message_id)
    if not success:
        raise HTTPException(status_code=404, detail="Message could not be deleted")
    
    return {"detail": "Message deleted successfully"}
