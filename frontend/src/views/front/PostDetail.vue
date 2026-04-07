<template>
  <div class="post-detail" v-loading="loading">
    <article v-if="post">
      <h1>{{ post.title }}</h1>
      <div class="meta">
        <span>发布时间: {{ formatDate(post.published_at || post.created_at) }}</span>
        <span>阅读量: {{ post.views }}</span>
      </div>
      <div class="tags" v-if="post.tags && post.tags.length">
        <el-tag v-for="tag in post.tags" :key="tag.id" size="small">{{ tag.name }}</el-tag>
      </div>
      <div class="content" v-html="renderedContent"></div>
    </article>
    <div v-else-if="!loading">文章不存在</div>
     <div class="comments-section" v-if="post">
      <h3>评论 ({{ totalComments }})</h3>
      <!-- 评论表单（仅登录用户可见） -->
      <div class="comment-form" v-if="userStore.isAuthenticated()">
        <el-input
          v-model="newComment"
          type="textarea"
          :rows="4"
          placeholder="发表你的评论..."
        />
        <div class="form-actions">
          <el-button type="primary" @click="submitComment" :loading="submitting">发表评论</el-button>
        </div>
      </div>
      <div v-else class="login-tip">
        请 <router-link to="/login">登录</router-link> 后发表评论
      </div>

      <!-- 评论列表 -->
      <div class="comment-list" v-if="comments.length > 0">
        <div v-for="comment in comments" :key="comment.id" class="comment-item">
          <div class="comment-header">
            <span class="username">{{ comment.user_name }}</span>
            <span class="time">{{ formatDate(comment.created_at) }}</span>
          </div>
          <div class="comment-content">{{ comment.content }}</div>
        </div>
        <!-- 分页 -->
        <el-pagination
          v-if="totalComments > size"
          v-model:current-page="page"
          :page-size="size"
          :total="totalComments"
          layout="prev, pager, next"
          @current-change="fetchComments"
          small
          class="comment-pagination"
        />
      </div>
      <div v-else class="no-comments">暂无评论，来做第一个评论的人吧~</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue';
import { useRoute } from 'vue-router';
import { useUserStore } from '@/stores/user';
import { getPostBySlug } from '@/api/posts';
import { getTargetComments, createComment,type Comment } from '@/api/comments';
import { formatDate } from '@/utils/formatDate';
import { marked } from 'marked';
import 'highlight.js/styles/github.css';
// 配置 marked 使用 highlight.js
import { markedHighlight } from 'marked-highlight';
import hljs from 'highlight.js';
import { ElMessage } from 'element-plus';

marked.use(
  markedHighlight({
    langPrefix: 'hljs language-',
    highlight(code, lang, info) {
      const language = hljs.getLanguage(lang) ? lang : 'plaintext';
      return hljs.highlight(code, { language }).value;
    }
  })
);

// 现在可以正常解析了
// const html = marked.parse(yourMarkdownText);

const route = useRoute();
const userStore = useUserStore();
const post = ref<any>(null);
const loading = ref(false);

// 评论相关
const comments = ref<Comment[]>([]);
const totalComments = ref(0);
const page = ref(1);
const size = ref(10);
const newComment = ref('');
const submitting = ref(false);

const renderedContent = computed(() => {
  return post.value ? marked(post.value.content_md) : '';
});

const fetchPost = async () => {
  const slug = route.params.slug as string;
  if (!slug) return;
  loading.value = true;
  try {
    post.value = await getPostBySlug(slug);
  } catch (err) {
    console.error(err);
    post.value = null;
  } finally {
    loading.value = false;
  }
};

const fetchComments = async () => {
  if (!post.value) return;
  const res = await getTargetComments('post', post.value.id, page.value, size.value);
  comments.value = res.items;
  totalComments.value = res.total;
};

const submitComment = async () => {
  if (!newComment.value.trim()) {
    ElMessage.warning('评论内容不能为空');
    return;
  }
  submitting.value = true;
  try {
    const comment = await createComment({
      target_type: 'post',
      target_id: post.value.id,
      content: newComment.value.trim()
    });
    ElMessage.success('评论已提交，等待审核后显示');
    newComment.value = '';
    // 刷新评论列表（审核通过后才能看到，但可显示待审核状态？这里先不显示，直接刷新列表即可）
    await fetchComments();
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '评论失败');
  } finally {
    submitting.value = false;
  }
};

onMounted(() => {
  fetchPost().then(() => {
    
    if (post.value) fetchComments();
  });
});


</script>

<style scoped>
.post-detail {
  max-width: 800px;
  margin: 0 auto;
}
.post-detail h1 {
  font-size: 32px;
  margin-bottom: 20px;
  color: white;
}
.meta {
  color: rgba(255, 255, 255, 0.7);
  font-size: 14px;
  margin-bottom: 20px;
}
.tags {
  margin-bottom: 20px;
}
.tags :deep(.el-tag) {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: white;
}
.content {
  line-height: 1.8;
  font-size: 16px;
  color: rgba(255, 255, 255, 0.9);
}
.content :deep(pre) {
  background: rgba(0, 0, 0, 0.5);
  border: 1px solid rgba(255, 255, 255, 0.2);
  padding: 16px;
  border-radius: 8px;
  overflow-x: auto;
  color: white;
}
.content :deep(code) {
  font-family: 'Courier New', monospace;
  color: #debe79;
}
.content :deep(a) {
  color: #debe79;
  text-decoration: none;
}
.content :deep(a:hover) {
  text-decoration: underline;
}
.content :deep(p) {
  margin-bottom: 16px;
}
.content :deep(h1),
.content :deep(h2),
.content :deep(h3),
.content :deep(h4),
.content :deep(h5),
.content :deep(h6) {
  color: white;
  margin-top: 24px;
  margin-bottom: 16px;
}
.content :deep(img) {
  max-width: 100%;
  height: auto;
  margin: 16px 0;
  border-radius: 8px;
}

.comments-section {
  margin-top: 60px;
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  padding-top: 30px;
}
.comments-section h3 {
  font-size: 20px;
  margin-bottom: 20px;
  color: white;
}
.comment-form {
  margin-bottom: 30px;
}

.comment-form :deep(.el-textarea__inner) {
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.5);
  color: white;
}

.comment-form :deep(.el-textarea__inner::placeholder) {
  color: rgba(255, 255, 255, 0.7);
}

.form-actions {
  margin-top: 10px;
  text-align: right;
}
.login-tip {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.3);
  padding: 20px;
  text-align: center;
  margin-bottom: 20px;
  color: white;
}

.login-tip a {
  color: #debe79;
  text-decoration: none;
}
.comment-list {
  margin-top: 20px;
}
.comment-item {
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
  padding: 15px 0;
}
.comment-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 14px;
}
.username {
  font-weight: bold;
  color: #debe79;
}
.time {
  color: rgba(255, 255, 255, 0.7);
}
.comment-content {
  line-height: 1.5;
  color: rgba(255, 255, 255, 0.9);
}
.no-comments {
  color: rgba(255, 255, 255, 0.7);
  text-align: center;
  padding: 30px;
}
.comment-pagination {
  margin-top: 20px;
  text-align: center;
}
</style>