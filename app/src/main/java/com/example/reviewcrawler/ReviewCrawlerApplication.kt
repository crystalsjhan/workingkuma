package com.example.reviewcrawler

import android.app.Application
import android.util.Log

class ReviewCrawlerApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        
        // Python 초기화는 MainActivity에서 필요할 때만 수행
        // Application에서 미리 초기화하면 genericPlatform 오류 발생 가능
        Log.d("ReviewCrawler", "Application onCreate")
    }
}

