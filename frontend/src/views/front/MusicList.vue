<template>
  <div class="music-list">
    <h1>音乐列表</h1>
    <div class="grid">
      <div v-for="item in musicList" :key="item.id" class="card">
        <router-link :to="{ name: 'MusicDetail', params: { slug: item.slug } }">
          <img :src="item.cover || '/placeholder.png'" :alt="item.title" />
          <h3>{{ item.title }}</h3>
          <p>{{ item.producer }} | {{ item.style }}</p>
        </router-link>
      </div>
    </div>
    <el-pagination
      v-model:current-page="page"
      :total="total"
      layout="prev, pager, next"
      @current-change="fetchMusic"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { getMusicList,type Music } from '@/api/music';

const musicList = ref<Music[]>([]);
const total = ref(0);
const page = ref(1);
const size = ref(12);

const fetchMusic = async () => {
  const res = await getMusicList(page.value, size.value);
  musicList.value = res;
  total.value = res.length;
};

onMounted(fetchMusic);
</script>

<style scoped>
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 20px;
  margin: 20px 0;
}
.card {
  border: 1px solid #eee;
  border-radius: 8px;
  overflow: hidden;
  transition: 0.3s;
}
.card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}
.card a {
  text-decoration: none;
  color: inherit;
  display: block;
}
.card img {
  width: 100%;
  height: 200px;
  object-fit: cover;
}
.card h3 {
  margin: 10px;
  font-size: 16px;
  color: #333;
}
.card p {
  margin: 0 10px 10px;
  color: #666;
  font-size: 12px;
}
</style>