<template>
  <div>
    <div class="filter-bar">
      <el-select v-model="statusFilter" placeholder="评论状态" clearable @change="handleStatusChange">
        <el-option label="待审核" value="pending" />
        <el-option label="已通过" value="approved" />
        <el-option label="垃圾" value="spam" />
      </el-select>
    </div>

    <el-table :data="comments" border stripe>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="user_name" label="用户" width="120" />
      <el-table-column prop="content" label="内容" min-width="300" show-overflow-tooltip />
      <el-table-column prop="target_type" label="目标类型" width="100" />
      <el-table-column prop="target_id" label="目标ID" width="80" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 'approved' ? 'success' : row.status === 'pending' ? 'warning' : 'danger'">
            {{ row.status === 'approved' ? '已通过' : row.status === 'pending' ? '待审核' : '垃圾' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="时间" width="180" />
      <el-table-column label="操作" width="220" fixed="right">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" link type="success" @click="approve(row.id)">通过</el-button>
          <el-button v-if="row.status !== 'spam'" link type="danger" @click="reject(row.id)">标记垃圾</el-button>
          <el-button link type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="page"
      v-model:page-size="size"
      :total="total"
      layout="prev, pager, next"
      @current-change="fetchComments"
      style="margin-top: 20px; justify-content: flex-end"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { getCommentsByStatus, reviewComment, deleteComment,type Comment } from '@/api/comments';

const comments = ref<Comment[]>([]);
const total = ref(0);
const page = ref(1);
const size = ref(10);
const statusFilter = ref('pending');  // 默认显示待审核

const fetchComments = async () => {
  if (!statusFilter.value) return;
  const res = await getCommentsByStatus(statusFilter.value, page.value, size.value);
  comments.value = res.items;
  total.value = res.total;
};

const handleStatusChange = () => {
  page.value = 1;
  fetchComments();
};

const approve = async (id: number) => {
  await reviewComment(id, 'approved');
  ElMessage.success('已通过');
  fetchComments();
};

const reject = async (id: number) => {
  await reviewComment(id, 'spam');
  ElMessage.success('已标记为垃圾');
  fetchComments();
};

const handleDelete = async (id: number) => {
  await ElMessageBox.confirm('确定删除该评论吗？', '提示', { type: 'warning' });
  await deleteComment(id);
  ElMessage.success('删除成功');
  fetchComments();
};

onMounted(fetchComments);
</script>

<style scoped>
.filter-bar {
  margin-bottom: 20px;
}
</style>