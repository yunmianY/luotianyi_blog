<template>
  <el-form :model="form" label-width="100px">
    <el-form-item label="标题" required>
      <el-input v-model="form.title" />
    </el-form-item>
    <el-form-item label="P主">
      <el-input v-model="form.producer" />
    </el-form-item>
    <el-form-item label="风格">
      <el-select v-model="form.style">
        <el-option label="古风" value="古风" />
        <el-option label="电子" value="电子" />
        <el-option label="流行" value="流行" />
        <el-option label="摇滚" value="摇滚" />
        <el-option label="其他" value="其他" />
      </el-select>
    </el-form-item>
    <el-form-item label="BV号">
      <el-input v-model="form.bilibili_id" placeholder="如 BV1xx411c7mD" />
    </el-form-item>
    <el-form-item label="封面图">
      <div class="cover-section">
        <el-radio-group v-model="coverType" size="small">
          <el-radio-button value="url">输入URL</el-radio-button>
          <el-radio-button value="upload">上传图片</el-radio-button>
        </el-radio-group>
        
        <div v-if="coverType === 'url'" class="url-input">
          <el-input v-model="form.cover" placeholder="https://..." />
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
        
        <div v-if="form.cover" class="cover-preview-wrapper">
          <el-image 
            :src="form.cover" 
            fit="cover"
            class="cover-preview-image"
            :preview-src-list="[form.cover]"
          />
        </div>
      </div>
    </el-form-item>
    <el-form-item label="发行日期">
        <el-date-picker 
            v-model="form.release_date" 
            type="date" 
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
    />
    </el-form-item>
    <el-form-item label="歌词">
      <el-input v-model="form.lyrics" type="textarea" :rows="6" />
    </el-form-item>
    <el-form-item>
      <el-button type="primary" @click="save">保存</el-button>
      <el-button @click="router.back()">取消</el-button>
    </el-form-item>
  </el-form>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage, ElLoading } from 'element-plus';
import { Upload, Loading } from '@element-plus/icons-vue';
import { getMusicById, createMusic, updateMusic, type MusicCreate } from '@/api/music';
import { uploadImage } from '@/api/upload';

const route = useRoute();
const router = useRouter();
const coverType = ref<'url' | 'upload'>('url');
const tempCover = ref('');
const uploading = ref(false);

const form = ref<MusicCreate>({
  title: '',
  producer: '',
  style: '其他',
  bilibili_id: '',
  cover: '',
  lyrics: '',
  release_date: '',
});

const loadMusic = async (id: number) => {
  const loading = ElLoading.service({
    lock: true,
    text: '加载中...',
    background: 'rgba(0, 0, 0, 0.7)'
  });
  try {
    const music = await getMusicById(id);
    form.value = {
      title: music.title,
      producer: music.producer,
      style: music.style,
      bilibili_id: music.bilibili_id,
      cover: music.cover,
      lyrics: music.lyrics,
      release_date: music.release_date
    };
    if (music.cover) {
      coverType.value = 'url';
    }
  } catch (error) {
    ElMessage.error('加载音乐详情失败');
    console.error('加载音乐详情失败:', error);
  } finally {
    loading.close();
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
    form.value.cover = response.image_url;
    ElMessage.success('封面上传成功');
  } catch (error) {
    ElMessage.error('封面上传失败');
    console.error('封面上传失败:', error);
    tempCover.value = '';
  } finally {
    uploading.value = false;
  }
};

const save = async () => {
  if (!form.value.title) {
    ElMessage.warning('请输入标题');
    return;
  }
  const id = route.params.id as string;
  if (id && id !== 'create') {
    await updateMusic(parseInt(id), form.value);
    ElMessage.success('更新成功');
  } else {
    await createMusic(form.value);
    ElMessage.success('创建成功');
  }
  router.push('/admin/music');
};

onMounted(() => {
  const id = route.params.id;
  if (id && id !== 'create') loadMusic(parseInt(id as string));
});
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
</style>
