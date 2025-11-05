package com.example.reviewcrawler

import android.app.DatePickerDialog
import android.content.Intent
import android.os.Bundle
import android.view.View
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import com.example.reviewcrawler.databinding.ActivityMainBinding
import java.text.SimpleDateFormat
import java.util.*

class MainActivity : AppCompatActivity() {
    private lateinit var binding: ActivityMainBinding
    private var startDate: String? = null
    private var endDate: String? = null
    private val dateFormat = SimpleDateFormat("yyyy-MM-dd", Locale.getDefault())

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        binding.btnStartDate.setOnClickListener {
            showDatePicker(true)
        }

        binding.btnEndDate.setOnClickListener {
            showDatePicker(false)
        }

        binding.btnSearch.setOnClickListener {
            val productName = binding.etProductName.text.toString().trim()
            if (productName.isEmpty()) {
                Toast.makeText(this, "제품명을 입력해주세요", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }

            if (startDate == null) {
                Toast.makeText(this, "시작 날짜를 선택해주세요", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }

            binding.progressBar.visibility = View.VISIBLE
            binding.btnSearch.isEnabled = false

            // Python 크롤러 실행
            Thread {
                try {
                    android.util.Log.d("MainActivity", "=== Python 크롤링 시작 ===")
                    android.util.Log.d("MainActivity", "Python isStarted 체크: ${com.chaquo.python.Python.isStarted()}")
                    
                    // Python 초기화 - 항상 start()를 먼저 호출
                    if (!com.chaquo.python.Python.isStarted()) {
                        android.util.Log.d("MainActivity", "Python.start() 호출 시작...")
                        try {
                            com.chaquo.python.Python.start(
                                com.chaquo.python.android.AndroidPlatform(applicationContext)
                            )
                            android.util.Log.d("MainActivity", "Python.start() 호출 완료")
                            
                            // start() 호출 후 상태 확인
                            val isStartedAfter = com.chaquo.python.Python.isStarted()
                            android.util.Log.d("MainActivity", "Python.start() 후 isStarted(): $isStartedAfter")
                            
                            if (!isStartedAfter) {
                                throw Exception("Python.start() 호출 후에도 isStarted()가 false입니다")
                            }
                            android.util.Log.d("MainActivity", "Python 시작 성공")
                        } catch (e: Exception) {
                            android.util.Log.e("MainActivity", "Python.start() 예외 발생", e)
                            runOnUiThread {
                                binding.progressBar.visibility = View.GONE
                                binding.btnSearch.isEnabled = true
                                Toast.makeText(this, "Python 초기화 실패: ${e.message}", Toast.LENGTH_LONG).show()
                            }
                            return@Thread
                        }
                    } else {
                        android.util.Log.d("MainActivity", "Python 이미 시작됨")
                    }
                    
                    // Python 인스턴스 가져오기 (start()가 성공한 후에만 호출)
                    android.util.Log.d("MainActivity", "Python.getInstance() 호출 전...")
                    val python = com.chaquo.python.Python.getInstance()
                    android.util.Log.d("MainActivity", "Python 인스턴스 획득 성공")
                    
                    // 간단한 테스트로 Python이 작동하는지 확인
                    try {
                        val sysModule = python.getModule("sys")
                        android.util.Log.d("MainActivity", "Python sys 모듈 로드 성공")
                    } catch (e: Exception) {
                        android.util.Log.e("MainActivity", "Python sys 모듈 로드 실패", e)
                        throw Exception("Python 모듈 로드 실패: ${e.message}")
                    }
                    
                    val crawlerModule = python.getModule("crawler_main")
                    android.util.Log.d("MainActivity", "crawler_main 모듈 로드 성공")
                    
                    val reviewsJson = crawlerModule.callAttr(
                        "main",
                        productName,
                        startDate ?: "",
                        endDate ?: ""
                    ).toString()

                    runOnUiThread {
                        binding.progressBar.visibility = View.GONE
                        binding.btnSearch.isEnabled = true

                        if (reviewsJson.isNotEmpty() && reviewsJson != "[]") {
                            val intent = Intent(this, ReviewListActivity::class.java)
                            intent.putExtra("reviews_json", reviewsJson)
                            intent.putExtra("keyword", productName)
                            intent.putExtra("start_date", startDate)
                            intent.putExtra("end_date", endDate)
                            startActivity(intent)
                        } else {
                            Toast.makeText(this, "수집된 리뷰가 없습니다", Toast.LENGTH_SHORT).show()
                        }
                    }
                } catch (e: com.chaquo.python.PyException) {
                    runOnUiThread {
                        binding.progressBar.visibility = View.GONE
                        binding.btnSearch.isEnabled = true
                        val errorMsg = e.message ?: "알 수 없는 Python 오류"
                        android.util.Log.e("MainActivity", "Python PyException", e)
                        Toast.makeText(this, "크롤링 중 오류가 발생했습니다: $errorMsg", Toast.LENGTH_LONG).show()
                    }
                } catch (e: Exception) {
                    runOnUiThread {
                        binding.progressBar.visibility = View.GONE
                        binding.btnSearch.isEnabled = true
                        val errorMsg = e.message ?: "알 수 없는 오류"
                        android.util.Log.e("MainActivity", "크롤링 오류", e)
                        android.util.Log.e("MainActivity", "오류 스택 트레이스", e)
                        Toast.makeText(this, "크롤링 중 오류가 발생했습니다: $errorMsg", Toast.LENGTH_LONG).show()
                    }
                }
            }.start()
        }
    }

    private fun showDatePicker(isStartDate: Boolean) {
        val calendar = Calendar.getInstance()
        val year = calendar.get(Calendar.YEAR)
        val month = calendar.get(Calendar.MONTH)
        val day = calendar.get(Calendar.DAY_OF_MONTH)

        DatePickerDialog(
            this,
            { _, selectedYear, selectedMonth, selectedDay ->
                val selectedDate = Calendar.getInstance()
                selectedDate.set(selectedYear, selectedMonth, selectedDay)
                val dateString = dateFormat.format(selectedDate.time)

                if (isStartDate) {
                    startDate = dateString
                    binding.btnStartDate.text = dateString
                } else {
                    endDate = dateString
                    binding.btnEndDate.text = dateString
                }
            },
            year,
            month,
            day
        ).show()
    }
}

