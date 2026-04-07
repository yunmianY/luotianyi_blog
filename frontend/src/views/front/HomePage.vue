<template>
  <div class="page-news">
    <div class="container">


      <div class="item-all">
        <router-link v-for="post in posts" :key="post.id" :to="`/post/${post.slug}`" class="item">
          <div class="box">
            <div class="content">
              <h3 class="clamp1">
                <span>{{ getPostType(post) }}</span>
                {{ post.title }}
              </h3>
              <div class="desc">{{ post.summary || truncate(stripMarkdown(post.content_md), 100) }}</div>
              <div class="date">{{ formatDate(post.published_at || post.created_at) }}</div>
            </div>
            <div class="box-img">
              <img :src="post.cover_image || 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=anime%20style%20blog%20post%20cover&image_size=square'" alt="" />
            </div>
          </div>
        </router-link>
      </div>

      <a href="javascript:;" class="more-btn" @click="loadMore">
        <div class="box">
          加载更多<i>+</i>
        </div>
      </a>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { getPosts } from '@/api/posts';
import { formatDate } from '@/utils/formatDate';
import { stripMarkdown, truncate } from '@/utils/text';

const posts = ref<any[]>([]);
const total = ref(0);
const page = ref(1);
const size = ref(5);

const fetchPosts = async () => {
  const res = await getPosts(page.value, size.value);
  if (page.value === 1) {
    posts.value = res.items;
  } else {
    posts.value = [...posts.value, ...res.items];
  }
  total.value = res.total;
};

const loadMore = () => {
  if (posts.value.length < total.value) {
    page.value++;
    fetchPosts();
  }
};

const getPostType = (post: any) => {
  // 这里可以根据实际情况返回不同的类型
  return '公告';
};

onMounted(fetchPosts);
</script>

<style scoped>
.page-news {
  padding: 136px 0 80px;
  background: transparent;
  min-height: 100vh;
}

.page-news .container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}



.page-news .item-all {
  margin-top: 30px;
}

.page-news .item-all a.item {
  display: block;
  padding: 5px;
  background: rgb(2, 2, 2, 0.4);
  border-radius: 0 10px 0 10px;
  margin-bottom: 15px;
  border: transparent 1px solid;
  transition: all 0.3s ease;
  text-decoration: none;
}

.page-news .item-all a.item:hover {
  border: #e1b066 1px solid;
  box-shadow: inset 0 0 8px #e1b066, 0 0 8px #e1b066;
}

.page-news a.item .box {
  display: flex;
  flex-wrap: wrap;
  padding: 15px 12px;
  border-radius: 0 10px 0 10px;
  color: white;
  border: 1px solid rgba(255, 255, 255, .1);
  position: relative;
}

.page-news a.item .box .content {
  width: calc(100% - 290px);
}

.page-news a.item .box .content h3 {
  display: flex;
  align-items: center;
  font-size: 18px;
  font-weight: normal;
  margin: 0 0 15px 0;
}

.page-news a.item .box .content h3 span {
  background: #debe79;
  width: 36px;
  height: 18px;
  display: flex;
  justify-content: center;
  align-items: center;
  color: #212121;
  font-size: 10px;
  margin-right: 8px;
}

.page-news a.item .box .content .desc {
  margin-top: 15px;
  font-size: 14px;
  line-height: 1.5;
  color: #8e8e8e;
  margin-bottom: 15px;
}

.page-news a.item .box .content .date {
  font-size: 12px;
  position: absolute;
  left: 12px;
  bottom: 12px;
  color: #a9956b;
}

.page-news a.item .box .box-img {
  width: 290px;
  height: 110px;
  overflow: hidden;
  border-radius: 6px;
}

.page-news a.item .box .box-img img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: all 0.3s ease;
}

.page-news a.item:hover .box .box-img img {
  transform: scale(1.1);
}

.page-news a.more-btn {
  display: block;
  background: rgb(2, 2, 2, 0.4);
  padding: 2px;
  border-radius: 8px;
  border: transparent 1px solid;
  transition: all 0.3s ease;
  text-decoration: none;
  margin-top: 30px;
}

.page-news a.more-btn:hover {
  border: #e1b066 1px solid;
  box-shadow: inset 0 0 8px #e1b066, 0 0 8px #e1b066;
}

.page-news a.more-btn .box {
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  height: 32px;
  color: #e1b066;
  font-size: 16px;
  border: 1px solid rgba(255, 255, 255, .1);
}

.page-news a.more-btn .box i {
  display: inline-block;
  margin-left: 36px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .page-news a.item .box .content {
    width: 100%;
    margin-bottom: 15px;
  }
  
  .page-news a.item .box .box-img {
    width: 100%;
    height: 200px;
  }
  
  .page-news a.item .box .content .date {
    position: relative;
    left: 0;
    bottom: 0;
  }
}
</style>