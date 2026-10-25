"""
URL phishing inference service orchestration.
CRITICAL CONSTRAINT: No remote network traffic or URL fetching.
"""
from link.src.preprocessing.cleaner import UrlCleaner
from link.src.features.extractor import UrlFeatureExtractor
from .model_loader import registry
from ..schemas.url import UrlPredictRequest, UrlPredictResponse


class LinkInferenceService:
    @staticmethod
    def predict(req: UrlPredictRequest) -> UrlPredictResponse:
        # 1. Safely parse URL components purely lexically
        components = UrlCleaner.parse_components(req.url)

        # 2. Extract statistical and structural lexical features
        extractor = UrlFeatureExtractor()
        features = extractor.extract_features(components)

        # 3. Perform model scoring via registry pipeline
        pipeline = registry.link_pipeline
        result = pipeline.predict(features)
        version = str(pipeline.metadata.get("version", "1.0.0")) if pipeline and pipeline.metadata else "1.0.0"

        return UrlPredictResponse(
            label=result["label"],
            score=result["score"],
            level=result["level"],
            reasons=result["reasons"],
            model_version=version,
            is_mock=result.get("is_mock", False)
        )
