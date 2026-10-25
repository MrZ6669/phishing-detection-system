<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Services\MlInferenceClient;
use Illuminate\Http\JsonResponse;
use Illuminate\Support\Facades\DB;
use Exception;

class HealthController extends Controller
{
    protected MlInferenceClient $mlClient;

    public function __construct(MlInferenceClient $mlClient)
    {
        $this->mlClient = $mlClient;
    }

    public function status(): JsonResponse
    {
        $dbStatus = 'ok';
        try {
            DB::connection()->getPdo();
        } catch (Exception $e) {
            $dbStatus = 'disconnected';
        }

        $mlHealth = $this->mlClient->checkHealth();

        return response()->json([
            'status'    => 'ok',
            'database'  => $dbStatus,
            'ml_service' => $mlHealth,
            'timestamp' => now()->toIso8601String(),
        ]);
    }
}
