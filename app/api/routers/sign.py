from fastapi import APIRouter
from app.api.schemas.sign import RecognizeRequest, RecognizeResponse
from app.api.services import sign_logic, sign_model

router = APIRouter(prefix="/sign", tags=["sign"])


@router.post("/recognize", response_model=RecognizeResponse)
def recognize(req: RecognizeRequest):
    word, confidence = sign_model.predict(req.frames, req.fps)
    result = sign_logic.handle_word(word)
    return {**result, "word": word, "confidence": confidence}