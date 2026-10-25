<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class ScanRecord extends Model
{
    protected $table = 'scan_records';

    /**
     * Stored fields strictly preserve security & privacy:
     * NEVER store full email content or private credentials.
     */
    protected $fillable = [
        'input_hash',   // SHA-256 hash of payload
        'type',         // 'email' or 'url'
        'label',        // 'legitimate' or 'phishing'
        'score',        // Float probability 0.0 - 1.0
        'level',        // 'low', 'medium', 'high'
        'metadata',     // JSON summary (reasons, extracted domains count)
    ];

    protected $casts = [
        'score'    => 'float',
        'metadata' => 'array',
    ];
}
