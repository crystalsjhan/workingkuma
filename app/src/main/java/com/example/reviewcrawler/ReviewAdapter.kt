package com.example.reviewcrawler

import android.content.Intent
import android.net.Uri
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.RecyclerView
import com.example.reviewcrawler.databinding.ItemReviewBinding

class ReviewAdapter(
    private val reviews: List<Review>,
    private val onLinkClick: (Review) -> Unit
) : RecyclerView.Adapter<ReviewAdapter.ReviewViewHolder>() {

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): ReviewViewHolder {
        val binding = ItemReviewBinding.inflate(
            LayoutInflater.from(parent.context),
            parent,
            false
        )
        return ReviewViewHolder(binding)
    }

    override fun onBindViewHolder(holder: ReviewViewHolder, position: Int) {
        holder.bind(reviews[position])
    }

    override fun getItemCount(): Int = reviews.size

    inner class ReviewViewHolder(
        private val binding: ItemReviewBinding
    ) : RecyclerView.ViewHolder(binding.root) {

        fun bind(review: Review) {
            binding.tvSource.text = review.source
            binding.tvAuthor.text = review.author
            binding.tvDate.text = "${review.date} ${review.time}"
            binding.tvContent.text = review.translatedContent.ifEmpty { review.content }
            binding.tvLink.text = review.link

            // 감정에 따라 색상 설정
            val sentimentColor = when (review.sentiment) {
                "positive" -> ContextCompat.getColor(binding.root.context, R.color.positive_color)
                "negative" -> ContextCompat.getColor(binding.root.context, R.color.negative_color)
                else -> ContextCompat.getColor(binding.root.context, android.R.color.darker_gray)
            }

            val sentimentText = when (review.sentiment) {
                "positive" -> "긍정"
                "negative" -> "부정"
                else -> "중립"
            }

            binding.tvSentiment.text = sentimentText
            binding.tvSentiment.setBackgroundColor(sentimentColor)

            // 링크 클릭 이벤트
            binding.tvLink.setOnClickListener {
                onLinkClick(review)
            }
        }
    }
}

