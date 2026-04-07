<template>
  <div v-if="music" class="music-detail">
    <h1>{{ music.title }}</h1>
    <div class="info">
      <span>P主：{{ music.producer }}</span>
      <span>风格：{{ music.style }}</span>
      <span>播放量：{{ music.plays }}</span>
      <span>发行日期：{{ music.release_date }}</span>
    </div>
    <div class="player" v-if="music.bilibili_id">
      <iframe :src="`//player.bilibili.com/player.html?bvid=${music.bilibili_id}&page=1`" scrolling="no" border="0" frameborder="no" framespacing="0" allowfullscreen="true"></iframe>
    </div>
    <div class="lyrics">
      <h3>歌词</h3>
      <pre>{{ music.lyrics }}</pre>
    </div>
  </div>
  <div v-else>加载中...</div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue';
import { useRoute } from 'vue-router';
import { getMusicBySlug,type Music } from '@/api/music';

const route = useRoute();
const music = ref<Music | null>(null);

const loadMusic = async () => {
  const slug = route.params.slug as string;
  if (slug) {
    music.value = await getMusicBySlug(slug);
  }
};

onMounted(loadMusic);

// 监听路由变化，确保 slug 变化时重新加载
watch(() => route.params.slug, () => {
  loadMusic();
});
</script>

<style scoped>
.music-detail {
  max-width: 800px;
  margin: 0 auto;
}
.info {
  display: flex;
  gap: 20px;
  color: #666;
  margin: 20px 0;
}
.player iframe {
  width: 100%;
  height: 450px;
}
.lyrics pre {
  background: #f5f5f5;
  padding: 20px;
  border-radius: 8px;
  white-space: pre-wrap;
  font-family: inherit;
}
</style>