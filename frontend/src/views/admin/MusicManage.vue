<template>
  <div>
    <el-button type="primary" @click="router.push('/admin/music/create')">新建音乐</el-button>
    <el-table :data="musicList" border style="margin-top:20px">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="producer" label="P主" />
      <el-table-column prop="style" label="风格" />
      <el-table-column prop="plays" label="播放量" width="100" />
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button link type="primary" @click="router.push(`/admin/music/edit/${row.id}`)">编辑</el-button>
          <el-button link type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-pagination
      v-model:current-page="page"
      v-model:page-size="size"
      :total="total"
      layout="prev, pager, next"
      @current-change="fetchMusic"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage, ElMessageBox } from 'element-plus';
import { getMusicList, deleteMusic,type Music } from '@/api/music';

const router = useRouter();
const musicList = ref<Music[]>([]);
const total = ref(0);
const page = ref(1);
const size = ref(10);

const fetchMusic = async () => {
  const res = await getMusicList(page.value, size.value);
  musicList.value = res;
  total.value = res.length; // 后端应返回 total，简单处理
};

const handleDelete = async (id: number) => {
  await ElMessageBox.confirm('确定删除吗？', '提示', { type: 'warning' });
  await deleteMusic(id);
  ElMessage.success('删除成功');
  fetchMusic();
};

onMounted(fetchMusic);
</script>