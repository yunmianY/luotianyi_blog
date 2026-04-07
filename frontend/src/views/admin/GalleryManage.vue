<template>
  <div class="gallery-admin">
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
          上传图片
        </el-button>
        <el-button :icon="Refresh" @click="fetchImages">刷新</el-button>
      </div>

      <!-- 空状态 -->
      <el-empty v-if="images.length === 0 && !loading" description="暂无数据" />

      <!-- 加载中 -->
      <el-skeleton v-if="loading" :rows="8" animated />

      <!-- 表格 -->
      <el-table
        v-else
        :data="images"
        border
        stripe
        style="width: 100%"
        v-loading="loading"
      >
        <el-table-column prop="id" label="ID" width="80" sortable />
        
        <el-table-column label="缩略图" width="100" align="center">
          <template #default="{ row }">
            <el-image
              :src="row.thumbnail_url || row.image_url"
              fit="cover"
              :preview-src-list="[row.image_url]"
              :preview-teleported="true"
              style="width: 60px; height: 60px; border-radius: 4px"
            />
          </template>
        </el-table-column>
        
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
        
        <el-table-column prop="artist" label="画师" width="120" />
        
        <el-table-column prop="likes" label="点赞数" width="80" sortable />
        
        <el-table-column prop="is_carousel" label="轮播" width="80" align="center">
          <template #default="{ row }">
            <el-switch
              v-model="row.is_carousel"
              :loading="carouselLoading[row.id]"
              @change="updateCarousel(row)"
            />
          </template>
        </el-table-column>
        
        <el-table-column prop="created_at" label="创建时间" width="160">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button link @click="openEditDialog(row)">编辑</el-button>
            <el-button 
              link 
              type="danger" 
              :loading="deleteLoading[row.id]"
              @click="handleDelete(row.id)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-if="total > 0"
        v-model:current-page="page"
        v-model:page-size="size"
        :total="total"
        :page-sizes="[10, 20, 30, 50]"
        layout="total, sizes, prev, pager, next, jumper"
        @current-change="handlePageChange"
        @size-change="handleSizeChange"
      />

      <!-- 上传弹窗 -->
      <el-dialog
        v-model="uploadVisible"
        title="上传图片"
        width="600px"
        :close-on-click-modal="false"
        @close="resetUpload"
      >
        <el-form :model="uploadForm" label-width="80px">
          <el-form-item label="描述">
            <el-input 
              v-model="uploadForm.description" 
              type="textarea" 
              :rows="3" 
              placeholder="请输入图片描述"
            />
          </el-form-item>
          <el-form-item label="画师">
            <el-input 
              v-model="uploadForm.artist" 
              placeholder="请输入画师名称"
            />
          </el-form-item>
          <el-form-item label="轮播">
            <el-switch v-model="uploadForm.is_carousel" />
          </el-form-item>
        </el-form>
        <el-upload
          ref="uploadRef"
          drag
          action="#"
          :auto-upload="false"
          :on-change="handleFileChange"
          :on-remove="handleFileRemove"
          multiple
          :limit="5"
          :on-exceed="handleExceed"
        >
          <el-icon class="el-icon--upload" :size="48"><UploadFilled /></el-icon>
          <div class="el-upload__text">
            将文件拖到此处，或<em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              支持 jpg/png/gif 格式，单个文件不超过 10MB，最多 5 个文件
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

      <!-- 编辑弹窗 -->
      <el-dialog
        v-model="editVisible"
        title="编辑图片"
        width="500px"
        :close-on-click-modal="false"
      >
        <el-form :model="editForm" label-width="80px">
          <el-form-item label="图片">
            <el-image
              :src="editForm.thumbnail_url || editForm.image_url"
              fit="cover"
              style="width: 150px; height: 150px; border-radius: 4px"
            />
          </el-form-item>
          <el-form-item label="描述">
            <el-input 
              v-model="editForm.description" 
              type="textarea" 
              :rows="3" 
              placeholder="请输入图片描述"
            />
          </el-form-item>
          <el-form-item label="画师">
            <el-input 
              v-model="editForm.artist" 
              placeholder="请输入画师名称"
            />
          </el-form-item>
          <el-form-item label="轮播">
            <el-switch v-model="editForm.is_carousel" />
          </el-form-item>
        </el-form>
        <template #footer>
          <span class="dialog-footer">
            <el-button @click="editVisible = false">取消</el-button>
            <el-button type="primary" :loading="editing" @click="handleEditSubmit">
              保存
            </el-button>
          </span>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive, computed } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage, ElMessageBox } from 'element-plus';
import { 
  Upload, 
  Refresh, 
  UploadFilled 
} from '@element-plus/icons-vue';
import { useUserStore } from '@/stores/user';
import { getGallery, deleteGallery, updateGallery, createGallery } from '@/api/gallery';
import { uploadImage } from '@/api/upload';
import type { GalleryItem } from '@/api/gallery';

const router = useRouter();
const userStore = useUserStore();
const uploadRef = ref();

// ========== 权限验证 ==========
const hasPermission = computed(() => {
  return userStore.isAuthenticated() && userStore.role === 'admin';
});

// ========== 状态管理 ==========
const images = ref<GalleryItem[]>([]);
const page = ref(1);
const size = ref(10);
const total = ref(0);
const loading = ref(false);
const uploadVisible = ref(false);
const editVisible = ref(false);
const uploading = ref(false);
const editing = ref(false);
const carouselLoading = reactive<Record<number, boolean>>({});
const deleteLoading = reactive<Record<number, boolean>>({});
const fileList = ref<any[]>([]);

const uploadForm = reactive({
  description: '',
  artist: '',
  is_carousel: false
});

const editForm = reactive({
  id: 0,
  image_url: '',
  thumbnail_url: '',
  description: '',
  artist: '',
  is_carousel: false
});

// ========== 生命周期 ==========
onMounted(() => {
  if (!hasPermission.value) {
    ElMessage.warning('无权限访问');
    return;
  }
  fetchImages();
});

// ========== 方法 ==========
/**
 * 获取图库数据
 */
const fetchImages = async () => {
  loading.value = true;
  try {
    const res = await getGallery(page.value, size.value);
    images.value = res;
    total.value = res.length;
  } catch (error: any) {
    ElMessage.error(error.message || '加载失败');
    console.error('获取图库失败:', error);
  } finally {
    loading.value = false;
  }
};

/**
 * 分页改变处理
 */
const handlePageChange = (newPage: number) => {
  if (typeof newPage !== 'number') {
    console.error('分页参数错误:', newPage);
    return;
  }
  
  page.value = newPage;
  fetchImages();
};

/**
 * 每页条数变化
 */
const handleSizeChange = (newSize: number) => {
  size.value = newSize;
  page.value = 1;
  fetchImages();
};

/**
 * 更新轮播状态
 */
const updateCarousel = async (row: GalleryItem) => {
  carouselLoading[row.id] = true;
  try {
    await updateGallery(row.id, { is_carousel: row.is_carousel });
    ElMessage.success('更新成功');
  } catch (error) {
    row.is_carousel = !row.is_carousel;
    ElMessage.error('更新失败');
  } finally {
    carouselLoading[row.id] = false;
  }
};

/**
 * 删除图片
 */
const handleDelete = async (id: number) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这张图片吗？',
      '警告',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    );
    
    deleteLoading[id] = true;
    await deleteGallery(id);
    ElMessage.success('删除成功');
    fetchImages();
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '删除失败');
    }
  } finally {
    deleteLoading[id] = false;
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
  // 只在文件状态为 ready 时添加，避免重复添加
  if (file.status === 'ready') {
    // 检查是否已经存在相同 uid 的文件
    const exists = fileList.value.some(item => item.uid === file.uid);
    if (!exists) {
      fileList.value.push(file);
    }
  }
};

/**
 * 文件移除
 */
const handleFileRemove = (file: any) => {
  const index = fileList.value.findIndex(item => item.uid === file.uid);
  if (index !== -1) {
    fileList.value.splice(index, 1);
  }
};

/**
 * 重置上传表单
 */
const resetUpload = () => {
  uploadForm.description = '';
  uploadForm.artist = '';
  uploadForm.is_carousel = false;
  fileList.value = [];
  uploadRef.value?.clearFiles();
};

/**
 * 提交上传
 */
const handleUploadSubmit = async () => {
  if (uploading.value) return; // 防止重复点击
  
  if (fileList.value.length === 0) {
    ElMessage.warning('请选择要上传的图片');
    return;
  }

  uploading.value = true;
  try {
    // 复制fileList，避免在循环过程中被修改
    const filesToUpload = [...fileList.value];
    
    // 上传开始前清空fileList，避免重复上传
    fileList.value = [];
    
    for (const file of filesToUpload) {
      if (file.raw) {
        // 上传图片
        const uploadRes = await uploadImage(file.raw);
        // 创建图库记录
        await createGallery({
          image_url: uploadRes.image_url,
          thumbnail_url: uploadRes.thumbnail_url,
          description: uploadForm.description,
          artist: uploadForm.artist,
          is_carousel: uploadForm.is_carousel
        });
      }
    }
    
    ElMessage.success('上传成功');
    uploadVisible.value = false;
    resetUpload();
    fetchImages();
  } catch (error: any) {
    ElMessage.error(error.message || '上传失败');
    console.error('上传失败:', error);
  } finally {
    uploading.value = false;
  }
};

/**
 * 打开编辑对话框
 */
const openEditDialog = (row: GalleryItem) => {
  editForm.id = row.id;
  editForm.image_url = row.image_url;
  editForm.thumbnail_url = row.thumbnail_url || '';
  editForm.description = row.description || '';
  editForm.artist = row.artist || '';
  editForm.is_carousel = row.is_carousel;
  editVisible.value = true;
};

/**
 * 提交编辑
 */
const handleEditSubmit = async () => {
  editing.value = true;
  try {
    await updateGallery(editForm.id, {
      description: editForm.description,
      artist: editForm.artist,
      is_carousel: editForm.is_carousel
    });
    ElMessage.success('保存成功');
    editVisible.value = false;
    fetchImages();
  } catch (error: any) {
    ElMessage.error(error.message || '保存失败');
    console.error('保存失败:', error);
  } finally {
    editing.value = false;
  }
};

/**
 * 超出文件数量限制
 */
const handleExceed = () => {
  ElMessage.warning('最多只能上传 5 个文件');
};

/**
 * 格式化日期
 */
const formatDate = (dateStr: string) => {
  if (!dateStr) return '-';
  const date = new Date(dateStr);
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  });
};
</script>

<style scoped>
.gallery-admin {
  padding: 20px;
}

.toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

:deep(.el-table) {
  margin-top: 16px;
}

:deep(.el-pagination) {
  margin-top: 24px;
  justify-content: flex-end;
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
