<template>
  <div class="editor-container">
    <el-form :model="form" label-width="80px">
      <!-- 原有字段 -->
      <el-form-item label="标题">
        <el-input v-model="form.title" />
      </el-form-item>
      <el-form-item label="摘要">
        <el-input v-model="form.summary" type="textarea" :rows="2" />
      </el-form-item>
      <el-form-item label="封面图">
        <div class="cover-section">
          <el-radio-group v-model="coverType" size="small">
            <el-radio-button value="url">输入URL</el-radio-button>
            <el-radio-button value="upload">上传图片</el-radio-button>
          </el-radio-group>
          
          <div v-if="coverType === 'url'" class="url-input">
            <el-input v-model="form.cover_image" placeholder="https://..." />
            <div class="input-tip">支持 http:// 或 https:// 开头的图片链接</div>
          </div>
          
          <div v-else class="upload-area">
            <el-upload
              class="cover-uploader"
              action="#"
              :auto-upload="false"
              :on-change="handleCoverChange"
              :show-file-list="false"
              accept="image/*"
            >
              <img v-if="tempCover" :src="tempCover" class="cover-preview" />
              <el-button v-else type="primary">
                <el-icon><Upload /></el-icon>
                选择图片
              </el-button>
            </el-upload>
            <div v-if="uploading" class="uploading-text">
              <el-icon class="is-loading"><Loading /></el-icon>
              上传中...
            </div>
          </div>
          
          <div v-if="form.cover_image" class="cover-preview-wrapper">
            <el-image 
              :src="form.cover_image" 
              fit="cover"
              class="cover-preview-image"
              :preview-src-list="[form.cover_image]"
            />
          </div>
        </div>
      </el-form-item>
      <!-- 新增标签选择 -->
      <el-form-item label="标签">
        <el-select
          v-model="selectedTagIds"
          multiple
          filterable
          allow-create
          default-first-option
          placeholder="请选择或创建标签"
          style="width: 100%"
          @change="handleTagChange"
        >
          <el-option
            v-for="tag in allTags"
            :key="tag.id"
            :label="tag.name"
            :value="tag.id"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="状态">
        <el-radio-group v-model="form.status">
          <el-radio value="draft">草稿</el-radio>
          <el-radio value="published">发布</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="内容">
        <div ref="vditorRef" style="width: 100%; height: 500px"></div>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="savePost">保存</el-button>
        <el-button @click="router.back()">取消</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { Upload, Loading } from '@element-plus/icons-vue';
import Vditor from 'vditor';
import 'vditor/dist/index.css';
import { getPostById, createPost, updatePost,type PostCreate,type PostDetail, addTagsToPost, removeTagFromPost } from '@/api/posts';
import { getTags,type Tag } from '@/api/tags';
import { uploadImage } from '@/api/upload';

const route = useRoute();
const router = useRouter();
const vditorRef = ref<HTMLElement>();
let vditor: Vditor;

const coverType = ref<'url' | 'upload'>('url');
const tempCover = ref('');
const uploading = ref(false);

const form = ref<PostCreate>({
  title: '',
  content_md: '',
  summary: '',
  cover_image: '',
  status: 'draft'
});

const allTags = ref<Tag[]>([]);
const selectedTagIds = ref<number[]>([]);
const originalTagIds = ref<number[]>([]); // 用于比较变化

const loadTags = async () => {
  allTags.value = await getTags();
};

const loadPost = async (id: number) => {
  const post = await getPostById(id);
  form.value = {
    title: post.title,
    content_md: post.content_md || '',
    summary: post.summary,
    cover_image: post.cover_image,
    status: post.status === 'published' ? 'published' : 'draft'
  };
  if (vditor) vditor.setValue(form.value.content_md);
  // 设置已选标签
  selectedTagIds.value = post.tags.map(t => t.id);
  originalTagIds.value = [...selectedTagIds.value];
  // 设置封面图类型
  if (post.cover_image) {
    coverType.value = 'url';
  }
};

const handleCoverChange = (file: any) => {
  if (file.raw) {
    tempCover.value = URL.createObjectURL(file.raw);
    uploadCover(file.raw);
  }
};

const uploadCover = async (file: File) => {
  uploading.value = true;
  try {
    const response = await uploadImage(file);
    form.value.cover_image = response.image_url;
    ElMessage.success('封面上传成功');
  } catch (error) {
    ElMessage.error('封面上传失败');
    console.error('封面上传失败:', error);
    tempCover.value = '';
  } finally {
    uploading.value = false;
  }
};

const isValidUrl = (url: string): boolean => {
  if (!url) return false;
  try {
    new URL(url);
    return true;
  } catch {
    return false;
  }
};

const savePost = async () => {
  form.value.content_md = vditor.getValue();

  // 验证必填字段
  if (!form.value.title.trim()) {
    ElMessage.warning('请输入文章标题');
    return;
  }
  if (!form.value.content_md.trim()) {
    ElMessage.warning('请输入文章内容');
    return;
  }

  // 处理封面图：如果不是合法 URL，则移除该字段
  if (form.value.cover_image && !isValidUrl(form.value.cover_image)) {
    ElMessage.warning('封面图地址不是有效的 URL，已忽略');
    delete form.value.cover_image; // 删除该字段，后端将使用默认值 null
  }

  const id = route.params.id as string;
  let savedPost: any;
  if (id && id !== 'create') {
    savedPost = await updatePost(parseInt(id), form.value);
    ElMessage.success('更新成功');
  } else {
    savedPost = await createPost(form.value);
    ElMessage.success('创建成功');
  }
  // 处理标签关联
  const postId = savedPost.id;
  const added = selectedTagIds.value.filter(id => !originalTagIds.value.includes(id));
  const removed = originalTagIds.value.filter(id => !selectedTagIds.value.includes(id));
  for (const tagId of added) {
    await addTagsToPost(postId, [tagId]);
  }
  for (const tagId of removed) {
    await removeTagFromPost(postId, tagId);
  }
  router.push('/admin/posts');
};

const handleTagChange = (val: number[]) => {
  // 可选：如果允许创建新标签，可以在这里处理新建逻辑，暂不实现
};

onMounted(async () => {
  await loadTags();
  vditor = new Vditor(vditorRef.value!, {
    height: 500,
    mode: 'sv',
    cache: { enable: false },
    after: () => {
      const id = route.params.id;
      if (id && id !== 'create') loadPost(parseInt(id as string));
    }
  });
});

onUnmounted(() => vditor?.destroy());
</script>

<style scoped>
.cover-section {
  width: 100%;
}

.cover-section > * {
  margin-bottom: 12px;
}

.url-input {
  width: 100%;
}

.upload-area {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.cover-uploader {
  display: flex;
  justify-content: center;
}

.cover-preview {
  width: 200px;
  height: 200px;
  object-fit: cover;
  border: 2px solid #dcdfe6;
  border-radius: 4px;
  cursor: pointer;
}

.cover-preview:hover {
  border-color: #409eff;
}

.uploading-text {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #909399;
  font-size: 14px;
}

.cover-preview-wrapper {
  margin-top: 8px;
}

.cover-preview-image {
  width: 200px;
  height: 200px;
  border: 2px solid #dcdfe6;
  border-radius: 4px;
}

.input-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}
</style>