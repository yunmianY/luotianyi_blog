<template>
  <div>
    <div class="header-actions">
      <el-button type="primary" @click="goCreate">新建文章</el-button>
      <el-select v-model="statusFilter" placeholder="状态筛选" clearable @change="fetchPosts" style="width: 150px">
        <el-option label="已发布" value="published" />
        <el-option label="草稿" value="draft" />
        <el-option label="待审核" value="pending" />
      </el-select>
    </div>

    <el-table :data="posts" border style="margin-top: 20px">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="title" label="标题" min-width="200" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 'published' ? 'success' : row.status === 'draft' ? 'info' : 'warning'">
            {{ row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="views" label="阅读量" width="100" />
      <el-table-column prop="created_at" label="创建时间" width="180" />
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="editPost(row.id)">编辑</el-button>
          <el-button link type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="page"
      v-model:page-size="size"
      :total="total"
      layout="prev, pager, next"
      @current-change="fetchPosts"
      style="margin-top: 20px; justify-content: flex-end"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage, ElMessageBox } from 'element-plus';
import { getAdminPosts, deletePost, type Post } from '@/api/posts';

const router = useRouter();
const posts = ref<Post[]>([]);
const total = ref(0);
const page = ref(1);
const size = ref(10);
const statusFilter = ref('');

const fetchPosts = async () => {
  const res = await getAdminPosts(page.value, size.value, statusFilter.value);
  posts.value = res.items;
  total.value = res.total;
};

const goCreate = () => router.push('/admin/posts/create');
const editPost = (id: number) => router.push(`/admin/posts/edit/${id}`);

const handleDelete = async (id: number) => {
  await ElMessageBox.confirm('确定删除该文章吗？', '提示', { type: 'warning' });
  await deletePost(id);
  ElMessage.success('删除成功');
  fetchPosts();
};

onMounted(fetchPosts);
</script>

<style scoped>
.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>