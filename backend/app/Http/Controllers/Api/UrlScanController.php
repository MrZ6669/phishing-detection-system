<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Services\MlInferenceClient;
use App\Models\ScanRecord;
use Illuminate\Http\Request;
use Illuminate\Http\JsonResponse;
use Illuminate\Support\Facades\Log;
use Exception;

class UrlScanController extends Controller
{
    protected MlInferenceClient $mlClient;

    public function __construct(MlInferenceClient $mlClient)
    {
        $this->mlClient = $mlClient;
    }

    /**
     * Handles URL Scan requests.
     * Enforces length constraints and purely lexical evaluation.
     * Guaranteed Zero-Fetch: Server NEVER connects to or visits target URL.
     * Privacy: Only SHA-256 hash of URL is recorded; raw URL is not stored.
     */
    public function scan(Request $request): JsonResponse
    {
        $validated = $request->validate([
            'url' => ['required', 'string', 'min:3', 'max:4096'],
        ]);

        try {
            $result = $this->mlClient->predictUrl($validated['url']);

            // Calculate SHA-256 hash for privacy-safe history tracking (NO raw URL storage)
            $payloadHash = hash('sha256', $validated['url']);

            // Record anonymized scan audit metadata safely (fails open if DB temporarily unavailable)
            try {
                ScanRecord::create([
                    'input_hash' => $payloadHash,
                    'type'       => 'url',
                    'label'      => $result['label'],
                    'score'      => $result['score'],
                    'level'      => $result['level'],
                    'metadata'   => [
                        'reasons'       => $result['reasons'],
                        'model_version' => $result['model_version'] ?? '1.0.0',
                        'is_mock'       => $result['is_mock'] ?? false,
                    ],
                ]);
            } catch (Exception $dbEx) {
                Log::warning('Database unreachable for scan audit history: ' . $dbEx->getMessage());
            }

            return response()->json([
                'label'         => $result['label'],
                'score'         => $result['score'],
                'level'         => $result['level'],
                'reasons'       => $result['reasons'],
                'model_version' => $result['model_version'] ?? '1.0.0',
                'is_mock'       => $result['is_mock'] ?? false,
            ]);

        } catch (Exception $e) {
            return response()->json([
                'error'   => 'Inference failure',
                'message' => 'ML Inference Service is temporarily unavailable or returned an error.'
            ], 503);
        }
    }
}
