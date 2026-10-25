"""
Email phishing inference service orchestration.
"""
from mail.src.preprocessing.cleaner import EmailCleaner
from mail.src.features.extractor import EmailFeatureExtractor
from .model_loader import registry
from ..schemas.email import EmailPredictRequest, EmailPredictResponse


class MailInferenceService:
    @staticmethod
    def predict(req: EmailPredictRequest) -> EmailPredictResponse:
        # 1. Clean and normalize email text safely
        cleaned = EmailCleaner.clean_email(
            subject=req.subject or "",
            body=req.body,
            sender=req.sender or ""
        )

        # 2. Extract handcrafted security features
        extractor = EmailFeatureExtractor()
        handcrafted = extractor.extract_handcrafted(
            raw_subject=req.subject or "",
            raw_body=req.body,
            sender=req.sender or "",
            cleaned_data=cleaned
        )

        # 3. Perform model scoring via registry pipeline
        pipeline = registry.mail_pipeline
        result = pipeline.predict(cleaned_data=cleaned, handcrafted_features=handcrafted)
        version = str(pipeline.metadata.get("version", "1.0.0")) if pipeline and pipeline.metadata else "1.0.0"

        return EmailPredictResponse(
            label=result["label"],
            score=result["score"],
            level=result["level"],
            reasons=result["reasons"],
            extracted_urls=cleaned.get("urls", []),
            model_version=version,
            is_mock=result.get("is_mock", False)
        )
