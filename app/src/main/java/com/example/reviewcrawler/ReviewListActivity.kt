package com.example.reviewcrawler

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.view.View
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import com.example.reviewcrawler.databinding.ActivityReviewListBinding
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken

class ReviewListActivity : AppCompatActivity() {
    private lateinit var binding: ActivityReviewListBinding
    private lateinit var adapter: ReviewAdapter
    private var reviews: List<Review> = emptyList()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityReviewListBinding.inflate(layoutInflater)
        setContentView(binding.root)

        supportActionBar?.setDisplayHomeAsUpEnabled(true)
        supportActionBar?.title = "리뷰 목록"

        val reviewsJson = intent.getStringExtra("reviews_json") ?: ""
        val keyword = intent.getStringExtra("keyword") ?: ""

        if (reviewsJson.isNotEmpty()) {
            try {
                val gson = Gson()
                val type = object : TypeToken<List<Review>>() {}.type
                reviews = gson.fromJson(reviewsJson, type)

                if (reviews.isEmpty()) {
                    binding.tvNoReviews.visibility = View.VISIBLE
                    binding.rvReviews.visibility = View.GONE
                } else {
                    binding.tvNoReviews.visibility = View.GONE
                    binding.rvReviews.visibility = View.VISIBLE

                    adapter = ReviewAdapter(reviews) { review ->
                        // 링크 클릭 시 브라우저로 열기
                        val intent = Intent(Intent.ACTION_VIEW, Uri.parse(review.link))
                        startActivity(intent)
                    }
                    binding.rvReviews.layoutManager = LinearLayoutManager(this)
                    binding.rvReviews.adapter = adapter
                }
            } catch (e: Exception) {
                binding.tvNoReviews.visibility = View.VISIBLE
                binding.rvReviews.visibility = View.GONE
                e.printStackTrace()
            }
        } else {
            binding.tvNoReviews.visibility = View.VISIBLE
            binding.rvReviews.visibility = View.GONE
        }

        binding.btnShowGraph.setOnClickListener {
            val intent = Intent(this, GraphActivity::class.java)
            intent.putExtra("reviews_json", reviewsJson)
            intent.putExtra("keyword", keyword)
            startActivity(intent)
        }
    }

    override fun onSupportNavigateUp(): Boolean {
        onBackPressed()
        return true
    }
}

