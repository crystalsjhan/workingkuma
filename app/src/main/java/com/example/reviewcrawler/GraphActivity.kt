package com.example.reviewcrawler

import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import com.example.reviewcrawler.databinding.ActivityGraphBinding
import com.github.mikephil.charting.components.XAxis
import com.github.mikephil.charting.data.Entry
import com.github.mikephil.charting.data.LineData
import com.github.mikephil.charting.data.LineDataSet
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken
import java.text.SimpleDateFormat
import java.util.*

class GraphActivity : AppCompatActivity() {
    private lateinit var binding: ActivityGraphBinding

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityGraphBinding.inflate(layoutInflater)
        setContentView(binding.root)

        supportActionBar?.setDisplayHomeAsUpEnabled(true)
        val keyword = intent.getStringExtra("keyword") ?: "리뷰"
        supportActionBar?.title = "$keyword - 그래프"

        val reviewsJson = intent.getStringExtra("reviews_json") ?: ""

        if (reviewsJson.isNotEmpty()) {
            try {
                val gson = Gson()
                val type = object : TypeToken<List<Review>>() {}.type
                val reviews = gson.fromJson<List<Review>>(reviewsJson, type)

                setupChart(reviews)
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    private fun setupChart(reviews: List<Review>) {
        val chart = binding.lineChart

        // 날짜별로 긍정/부정 후기 수 집계
        val positiveMap = mutableMapOf<String, Int>()
        val negativeMap = mutableMapOf<String, Int>()

        val dateFormat = SimpleDateFormat("yyyy-MM-dd", Locale.getDefault())

        for (review in reviews) {
            val date = review.date
            if (date.isNotEmpty()) {
                when (review.sentiment) {
                    "positive" -> positiveMap[date] = (positiveMap[date] ?: 0) + 1
                    "negative" -> negativeMap[date] = (negativeMap[date] ?: 0) + 1
                }
            }
        }

        // 모든 날짜 수집
        val allDates = (positiveMap.keys + negativeMap.keys).sorted()

        // Entry 생성
        val positiveEntries = mutableListOf<Entry>()
        val negativeEntries = mutableListOf<Entry>()

        allDates.forEachIndexed { index, date ->
            val positiveCount = positiveMap[date] ?: 0
            val negativeCount = negativeMap[date] ?: 0

            positiveEntries.add(Entry(index.toFloat(), positiveCount.toFloat()))
            negativeEntries.add(Entry(index.toFloat(), negativeCount.toFloat()))
        }

        // LineDataSet 생성
        val positiveDataSet = LineDataSet(positiveEntries, "긍정적 리뷰")
        positiveDataSet.color = resources.getColor(com.example.reviewcrawler.R.color.positive_color, null)
        positiveDataSet.setCircleColor(resources.getColor(com.example.reviewcrawler.R.color.positive_color, null))
        positiveDataSet.lineWidth = 2f
        positiveDataSet.circleRadius = 4f
        positiveDataSet.setDrawValues(true)

        val negativeDataSet = LineDataSet(negativeEntries, "부정적 리뷰")
        negativeDataSet.color = resources.getColor(com.example.reviewcrawler.R.color.negative_color, null)
        negativeDataSet.setCircleColor(resources.getColor(com.example.reviewcrawler.R.color.negative_color, null))
        negativeDataSet.lineWidth = 2f
        negativeDataSet.circleRadius = 4f
        negativeDataSet.setDrawValues(true)

        // LineData 생성
        val lineData = LineData(positiveDataSet, negativeDataSet)
        chart.data = lineData

        // 차트 설정
        chart.description.isEnabled = false
        chart.legend.isEnabled = true
        chart.setTouchEnabled(true)
        chart.setDragEnabled(true)
        chart.setScaleEnabled(true)
        chart.setPinchZoom(true)

        // X축 설정
        val xAxis = chart.xAxis
        xAxis.position = XAxis.XAxisPosition.BOTTOM
        xAxis.setDrawGridLines(false)
        xAxis.granularity = 1f
        xAxis.labelCount = minOf(allDates.size, 10)

        // X축 레이블 커스터마이징
        xAxis.valueFormatter = object : com.github.mikephil.charting.formatter.ValueFormatter() {
            override fun getFormattedValue(value: Float): String {
                val index = value.toInt()
                return if (index >= 0 && index < allDates.size) {
                    val date = allDates[index]
                    // 날짜 형식 변환 (예: 2024-01-15 -> 01/15)
                    date.split("-").let {
                        if (it.size >= 3) "${it[1]}/${it[2]}" else date
                    }
                } else ""
            }
        }

        // Y축 설정
        val yAxisLeft = chart.axisLeft
        yAxisLeft.setDrawGridLines(true)
        yAxisLeft.axisMinimum = 0f

        val yAxisRight = chart.axisRight
        yAxisRight.isEnabled = false

        chart.invalidate()
    }

    override fun onSupportNavigateUp(): Boolean {
        onBackPressed()
        return true
    }
}

