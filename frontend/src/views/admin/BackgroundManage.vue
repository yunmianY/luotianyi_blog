<template>
  <div class="background-admin">
    <!-- 权限验证 -->
    <el-result v-if="!hasPermission" icon="warning" title="无权限访问">
      <template #sub-title>
        <p>你没有访问该页面的权限</p>
      </template>
      <template #extra>
        <el-button type="primary" @click="$router.back()">返回</el-button>
      </template>
    </el-result>

    <div v-else>
      <!-- 顶部操作栏 -->
      <div class="toolbar">
        <el-button type="primary" :icon="Upload" @click="openUploadDialog">
          上传背景图片
        </el-button>
        <el-button :icon="Refresh" @click="fetchBackgroundSettings">刷新</el-button>
      </div>

      <!-- 加载中 -->
      <el-skeleton v-if="loading" :rows="8" animated />

      <div v-else class="settings-container">
        <!-- 背景设置表单 -->
        <el-form :model="backgroundForm" label-width="120px">
          <el-form-item label="当前背景">
            <el-image
              v-if="backgroundForm.image_url"
              :src="backgroundForm.image_url"
              fit="cover"
              style="width: 300px; height: 150px; border-radius: 4px"
            />
            <div v-else class="no-background">
              暂无背景图片
            </div>
          </el-form-item>

          <el-form-item label="背景重复">
            <el-select v-model="backgroundForm.background_repeat" placeholder="请选择">
              <el-option label="不重复" value="no-repeat" />
              <el-option label="重复" value="repeat" />
              <el-option label="水平重复" value="repeat-x" />
              <el-option label="垂直重复" value="repeat-y" />
            </el-select>
          </el-form-item>

          <el-form-item label="背景位置">
            <el-select v-model="backgroundForm.background_position" placeholder="请选择">
              <el-option label="居中" value="center" />
              <el-option label="左上" value="top left" />
              <el-option label="右上" value="top right" />
              <el-option label="左下" value="bottom left" />
              <el-option label="右下" value="bottom right" />
              <el-option label="顶部" value="top" />
              <el-option label="底部" value="bottom" />
              <el-option label="左侧" value="left" />
              <el-option label="右侧" value="right" />
            </el-select>
          </el-form-item>

          <el-form-item label="背景大小">
            <el-select v-model="backgroundForm.background_size" placeholder="请选择">
              <el-option label="原始大小" value="auto" />
              <el-option label="覆盖" value="cover" />
              <el-option label="包含" value="contain" />
            </el-select>
          </el-form-item>

          <el-form-item label="背景附件">
            <el-select v-model="backgroundForm.background_attachment" placeholder="请选择">
              <el-option label="滚动" value="scroll" />
              <el-option label="固定" value="fixed" />
            </el-select>
          </el-form-item>

          <el-form-item label="背景颜色">
            <el-color-picker v-model="backgroundForm.background_color" />
          </el-form-item>

          <el-form-item>
            <el-button type="primary" :loading="saving" @click="saveBackgroundSettings">
              保存设置
            </el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 上传弹窗 -->
      <el-dialog
        v-model="uploadVisible"
        title="上传背景图片"
        width="600px"
        :close-on-click-modal="false"
        @close="resetUpload"
      >
        <el-upload
          ref="uploadRef"
          drag
          action="#"
          :auto-upload="false"
          :on-change="handleFileChange"
          :on-remove="handleFileRemove"
          :file-list="fileList"
          :limit="1"
          :on-exceed="handleExceed"
        >
          <el-icon class="el-icon--upload" :size="48"><UploadFilled /></el-icon>
          <div class="el-upload__text">
            将文件拖到此处，或<em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              支持 jpg/png/gif 格式，单个文件不超过 10MB
            </div>
          </template>
        </el-upload>
        <template #footer>
          <span class="dialog-footer">
            <el-button @click="uploadVisible = false">取消</el-button>
            <el-button type="primary" :loading="uploading" @click="handleUploadSubmit">
              上传
            </el-button>
          </span>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive, computed } from 'vue';
import { ElMessage } from 'element-plus';
import { 
  Upload, 
  Refresh, 
  UploadFilled 
} from '@element-plus/icons-vue';
import { useUserStore } from '@/stores/user';
import { uploadImage } from '@/api/upload';

const userStore = useUserStore();
const uploadRef = ref();

// ========== 权限验证 ==========
const hasPermission = computed(() => {
  return userStore.isAuthenticated() && userStore.role === 'admin';
});

// ========== 状态管理 ==========
const loading = ref(false);
const uploadVisible = ref(false);
const uploading = ref(false);
const saving = ref(false);
const fileList = ref<any[]>([]);

const backgroundForm = reactive({
  image_url: '',
  background_repeat: 'no-repeat',
  background_position: 'center',
  background_size: 'cover',
  background_attachment: 'fixed',
  background_color: '#f5f5f5'
});

// ========== 生命周期 ==========
onMounted(() => {
  if (!hasPermission.value) {
    ElMessage.warning('无权限访问');
    return;
  }
  fetchBackgroundSettings();
});

// ========== 方法 ==========
/**
 * 获取背景设置
 */
const fetchBackgroundSettings = async () => {
  loading.value = true;
  try {
    // 从localStorage获取背景设置
    const savedSettings = localStorage.getItem('backgroundSettings');
    if (savedSettings) {
      const settings = JSON.parse(savedSettings);
      Object.assign(backgroundForm, settings);
    }
  } catch (error: any) {
    ElMessage.error(error.message || '加载失败');
    console.error('获取背景设置失败:', error);
  } finally {
    loading.value = false;
  }
};

/**
 * 打开上传对话框
 */
const openUploadDialog = () => {
  uploadVisible.value = true;
};

/**
 * 文件选择变化
 */
const handleFileChange = (file: any) => {
  fileList.value = [file];
};

/**
 * 文件移除
 */
const handleFileRemove = () => {
  fileList.value = [];
};

/**
 * 重置上传表单
 */
const resetUpload = () => {
  fileList.value = [];
  uploadRef.value?.clearFiles();
};

/**
 * 提交上传
 */
const handleUploadSubmit = async () => {
  if (fileList.value.length === 0) {
    ElMessage.warning('请选择要上传的图片');
    return;
  }

  uploading.value = true;
  try {
    const file = fileList.value[0];
    if (file.raw) {
      // 上传图片
      const uploadRes = await uploadImage(file.raw);
      backgroundForm.image_url = uploadRes.image_url;
      ElMessage.success('上传成功');
      uploadVisible.value = false;
      resetUpload();
    }
  } catch (error: any) {
    ElMessage.error(error.message || '上传失败');
    console.error('上传失败:', error);
  } finally {
    uploading.value = false;
  }
};

/**
 * 保存背景设置
 */
const saveBackgroundSettings = async () => {
  saving.value = true;
  try {
    // 保存到localStorage
    localStorage.setItem('backgroundSettings', JSON.stringify(backgroundForm));
    ElMessage.success('保存成功');
    // 通知其他组件背景设置已更新
    window.dispatchEvent(new CustomEvent('backgroundUpdated', { detail: backgroundForm }));
  } catch (error: any) {
    ElMessage.error(error.message || '保存失败');
    console.error('保存背景设置失败:', error);
  } finally {
    saving.value = false;
  }
};

/**
 * 超出文件数量限制
 */
const handleExceed = () => {
  ElMessage.warning('只能上传 1 个文件');
};
</script>

<style scoped>
.background-admin {
  padding: 20px;
}

.toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.settings-container {
  background: #fff;
  padding: 24px;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.no-background {
  width: 300px;
  height: 150px;
  border: 1px dashed #d9d9d9;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
}

:deep(.el-form) {
  max-width: 600px;
}

:deep(.el-form-item) {
  margin-bottom: 20px;
}

:deep(.el-upload-dragger) {
  padding: 30px;
}

.el-upload__tip {
  text-align: center;
  color: var(--el-text-color-secondary);
}

.dialog-footer {
  width: 100%;
  display: flex;
  justify-content: flex-end;
}
</style>