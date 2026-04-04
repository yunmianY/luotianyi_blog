<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <div class="stats-grid">
      <el-card class="stat-card" shadow="hover">
        <div class="stat-icon blue">
          <el-icon><Document /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-label">总文章数</div>
          <div class="stat-value">{{ stats.total_posts }}</div>
        </div>
      </el-card>
      <el-card class="stat-card" shadow="hover">
        <div class="stat-icon green">
          <el-icon><ChatDotRound /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-label">总评论数</div>
          <div class="stat-value">{{ stats.total_comments }}</div>
        </div>
      </el-card>
      <el-card class="stat-card" shadow="hover">
        <div class="stat-icon orange">
          <el-icon><User /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-label">今日访客</div>
          <div class="stat-value">{{ stats.today_visitors }}</div>
        </div>
      </el-card>
      <el-card class="stat-card" shadow="hover">
        <div class="stat-icon red">
          <el-icon><Warning /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-label">待审核评论</div>
          <div class="stat-value">{{ stats.pending_comments }}</div>
        </div>
      </el-card>
    </div>

    <!-- 图表区域 -->
    <div class="charts-grid">
      <el-card class="chart-card" shadow="hover">
        <template #header>
          <span>近7天文章发布趋势</span>
        </template>
        <div ref="postChartRef" class="chart"></div>
      </el-card>
      <el-card class="chart-card" shadow="hover">
        <template #header>
          <span>近7天评论趋势</span>
        </template>
        <div ref="commentChartRef" class="chart"></div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue';
import * as echarts from 'echarts';
import { Document, ChatDotRound, User, Warning } from '@element-plus/icons-vue';
import { getDashboardStats,type DashboardStats,type DailyCount } from '@/api/dashboard';

const stats = ref<DashboardStats>({
  total_posts: 0,
  total_comments: 0,
  today_visitors: 0,
  pending_comments: 0
});
const postTrend = ref<DailyCount[]>([]);
const commentTrend = ref<DailyCount[]>([]);

const postChartRef = ref<HTMLElement>();
const commentChartRef = ref<HTMLElement>();
let postChart: echarts.ECharts | null = null;
let commentChart: echarts.ECharts | null = null;

const fetchData = async () => {
  const data = await getDashboardStats();
  stats.value = data.stats;
  postTrend.value = data.post_trend;
  commentTrend.value = data.comment_trend;
  renderCharts();
};

const renderCharts = () => {
  if (!postChartRef.value || !commentChartRef.value) return;

  const xAxisData = postTrend.value.map(item => item.date);
  const postCounts = postTrend.value.map(item => item.count);
  const commentCounts = commentTrend.value.map(item => item.count);

  if (postChart) postChart.dispose();
  postChart = echarts.init(postChartRef.value);
  postChart.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: xAxisData },
    yAxis: { type: 'value', name: '文章数' },
    series: [{ type: 'line', data: postCounts, smooth: true, lineStyle: { color: '#409eff' }, areaStyle: { opacity: 0.1 } }]
  });

  if (commentChart) commentChart.dispose();
  commentChart = echarts.init(commentChartRef.value);
  commentChart.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: xAxisData },
    yAxis: { type: 'value', name: '评论数' },
    series: [{ type: 'line', data: commentCounts, smooth: true, lineStyle: { color: '#67c23a' }, areaStyle: { opacity: 0.1 } }]
  });
};

onMounted(() => {
  fetchData();
  // 监听窗口大小变化，重新调整图表
  window.addEventListener('resize', () => {
    postChart?.resize();
    commentChart?.resize();
  });
});
</script>

<style scoped>
.dashboard {
  padding: 20px;
}
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 30px;
}
.stat-card {
  display: flex;
  align-items: center;
  padding: 20px;
}
.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 20px;
}
.stat-icon .el-icon {
  font-size: 32px;
  color: white;
}
.blue { background-color: #409eff; }
.green { background-color: #67c23a; }
.orange { background-color: #e6a23c; }
.red { background-color: #f56c6c; }
.stat-info {
  flex: 1;
}
.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}
.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}
.charts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}
.chart-card {
  height: 400px;
}
.chart {
  width: 100%;
  height: 320px;
}
</style>