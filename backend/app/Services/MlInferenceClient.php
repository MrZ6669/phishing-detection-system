<?php

namespace App\Services;

use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;
use Exception;

class MlInferenceClient
{
    protected string $baseUrl;
    protected int $timeout;

    public function __construct()
    {
        $this->baseUrl = rtrim(config('services.ml_service.url', env('ML_SERVICE_URL', 'http://ml_service:8001')), '/');
        $this->timeout = (int) env('ML_TIMEOUT_SECONDS', 10);
    }

    /**
     * Checks ML microservice health.
     */
    public function checkHealth(): array
    {
        try {
            $response = Http::timeout($this->timeout)->get("{$this->baseUrl}/health");
            if ($response->successful()) {
                return $response->json();
            }
            return ['status' => 'degraded', 'error' => $response->body()];
        } catch (Exception $e) {
            Log::error('ML Service unreachable during health check: ' . $e->getMessage());
            return ['status' => 'unavailable', 'error' => $e->getMessage()];
        }
    }

    /**
     * Dispatches email scan request to FastAPI ML service via HTTP.
     * PHP exec() is STRICTLY PROHIBITED.
     */
    public function predictEmail(string $body, ?string $subject = '', ?string $sender = ''): array
    {
        try {
            $response = Http::timeout($this->timeout)
                ->asJson()
                ->post("{$this->baseUrl}/predict/email", [
                    'subject' => $subject ?? '',
                    'body'    => $body,
                    'sender'  => $sender ?? '',
                ]);

            if ($response->successful()) {
                return $response->json();
            }

            Log::error('FastAPI Email inference error response: ' . $response->body());
            throw new Exception('Inference service returned error: ' . $response->status());
        } catch (Exception $e) {
            Log::error('FastAPI email request failed: ' . $e->getMessage());
            throw new Exception('ML Inference Service is temporarily unavailable.');
        }
    }

    /**
     * Dispatches URL scan request to FastAPI ML service via HTTP.
     */
    public function predictUrl(string $url): array
    {
        try {
            $response = Http::timeout($this->timeout)
                ->asJson()
                ->post("{$this->baseUrl}/predict/url", [
                    'url' => $url,
                ]);

            if ($response->successful()) {
                return $response->json();
            }

            Log::error('FastAPI URL inference error response: ' . $response->body());
            throw new Exception('Inference service returned error: ' . $response->status());
        } catch (Exception $e) {
            Log::error('FastAPI URL request failed: ' . $e->getMessage());
            throw new Exception('ML Inference Service is temporarily unavailable.');
        }
    }
}
