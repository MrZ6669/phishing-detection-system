<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Services\MlInferenceClient;
use App\Models\ScanRecord;
use Illuminate\Http\Request;
use Illuminate\Http\JsonResponse;
use Illuminate\Support\Facades\Log;
use Exception;

class EmailScanController extends Controller
{
    protected MlInferenceClient $mlClient;

    public function __construct(MlInferenceClient $mlClient)
    {
        $this->mlClient = $mlClient;
    }

    /**
     * Handles Email Scan requests.
     * Enforces length constraints, sanitization, and ML inference delegation.
     * Guaranteed Email Privacy: Full email bodies and raw HTML are NEVER stored.
     */
    public function scan(Request $request): JsonResponse
    {
        $validated = $request->validate([
            'subject' => ['nullable', 'string', 'max:5000'],
            'body'    => ['required', 'string', 'min:1', 'max:100000'],
            'sender'  => ['nullable', 'string', 'max:320'],
        ]);

        try {
            $result = $this->mlClient->predictEmail(
                $validated['body'],
                $validated['subject'] ?? '',
                $validated['sender'] ?? ''
            );

            // Calculate privacy-safe SHA-256 hash for audit tracking (NO body or raw content)
            $payloadHash = hash('sha256', ($validated['subject'] ?? '') . $validated['body']);

            // Record anonymized scan audit metadata safely (fails open if DB temporarily unavailable)
            try {
                ScanRecord::create([
                    'input_hash' => $payloadHash,
                    'type'       => 'email',
                    'label'      => $result['label'],
                    'score'      => $result['score'],
                    'level'      => $result['level'],
                    'metadata'   => [
                        'reasons'         => $result['reasons'],
                        'extracted_count' => count($result['extracted_urls'] ?? []),
                        'model_version'   => $result['model_version'] ?? '1.0.0',
                        'is_mock'         => $result['is_mock'] ?? false,
                    ],
                ]);
            } catch (Exception $dbEx) {
                Log::warning('Database unreachable for scan audit history: ' . $dbEx->getMessage());
            }

            return response()->json([
                'label'          => $result['label'],
                'score'          => $result['score'],
                'level'          => $result['level'],
                'reasons'        => $result['reasons'],
                'extracted_urls' => $result['extracted_urls'] ?? [],
                'model_version'  => $result['model_version'] ?? '1.0.0',
                'is_mock'        => $result['is_mock'] ?? false,
            ]);

        } catch (Exception $e) {
            return response()->json([
                'error'   => 'Inference failure',
                'message' => 'ML Inference Service is temporarily unavailable or returned an error.'
            ], 503);
        }
    }
}
