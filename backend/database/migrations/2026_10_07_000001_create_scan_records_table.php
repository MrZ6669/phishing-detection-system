<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('scan_records', function (Blueprint $table) {
            $table->id();
            $table->string('input_hash', 64)->index();
            $table->enum('type', ['email', 'url'])->index();
            $table->string('label', 32);
            $table->decimal('score', 5, 4);
            $table->enum('level', ['low', 'medium', 'high']);
            $table->json('metadata')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('scan_records');
    }
};
