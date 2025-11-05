package com.example.reviewcrawler

import java.io.Serializable

data class Review(
    val keyword: String,
    val source: String,
    val link: String,
    val date: String,
    val time: String,
    val author: String,
    val content: String,
    val translatedContent: String,
    val sentiment: String // "positive", "negative", "neutral"
) : Serializable

