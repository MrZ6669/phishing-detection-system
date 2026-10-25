<?php

use Illuminate\Support\Facades\Route;
use App\Http\Controllers\Api\EmailScanController;
use App\Http\Controllers\Api\UrlScanController;
use App\Http\Controllers\Api\HealthController;

/*
|--------------------------------------------------------------------------
| API Routes
|--------------------------------------------------------------------------
|
| Public Phishing Detection API Endpoints.
| Throttled to prevent Denial of Service and scraping attacks.
|
*/

Route::get('/health', [HealthController::class, 'status']);

Route::middleware(['throttle:60,1'])->group(function () {
    Route::post('/predict/email', [EmailScanController::class, 'scan']);
    Route::post('/predict/url', [UrlScanController::class, 'scan']);
});
