<template>
  <div class="profile-page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>个人中心</span>
        </div>
      </template>

      <div class="profile-content">
        <div class="avatar-section">
          <div class="avatar-container">
            <el-avatar :size="120" :src="userAvatar" class="avatar">
              {{ username.charAt(0).toUpperCase() }}
            </el-avatar>
            <el-button type="primary" class="change-avatar-btn" @click="handleAvatarUpload">
              <el-icon><Upload /></el-icon>
              更换头像
            </el-button>
          </div>
        </div>

        <div class="info-section">
          <el-form :model="userInfo" label-width="100px">
            <el-form-item label="头像">
              <div class="avatar-display">
                <el-avatar :size="80" :src="userAvatar" class="form-avatar">
                  {{ username.charAt(0).toUpperCase() }}
                </el-avatar>
                <span class="avatar-hint">点击上方更换头像</span>
              </div>
            </el-form-item>
            <el-form-item label="用户名">
              <el-input v-model="userInfo.username" disabled />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="userInfo.email" />
            </el-form-item>
            <el-form-item label="角色">
              <el-input v-model="userInfo.role" disabled />
            </el-form-item>
            <el-form-item label="注册时间">
              <el-input v-model="userInfo.created_at" disabled />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleSave">保存修改</el-button>
              <el-button @click="handleCancel">取消</el-button>
            </el-form-item>
          </el-form>
        </div>
      </div>
    </el-card>

    <!-- 头像上传对话框 -->
    <el-dialog title="上传头像" v-model="uploadDialogVisible" width="400px">
      <el-upload
        class="avatar-uploader"
        action="#"
        :auto-upload="false"
        :on-change="handleAvatarChange"
        :show-file-list="false"
        accept="image/*"
      >
        <img v-if="tempAvatar" :src="tempAvatar" class="avatar-preview" />
        <el-button v-else type="primary">
          <el-icon><Upload /></el-icon>
          选择图片
        </el-button>
      </el-upload>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="uploadDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleAvatarSubmit">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage, ElLoading } from 'element-plus';
import { Upload } from '@element-plus/icons-vue';
import { useUserStore } from '@/stores/user';
import { getUserById, updateUser, uploadAvatar } from '@/api/auth';

const router = useRouter();
const userStore = useUserStore();
const uploadDialogVisible = ref(false);
const tempAvatar = ref('');
const selectedFile = ref<File | null>(null);

const username = computed(() => userStore.username);
const role = computed(() => userStore.role);
const userAvatar = computed(() => userStore.avatar);

const userInfo = ref({
  username: userStore.username,
  email: '',
  role: userStore.role,
  created_at: ''
});

const loadUserInfo = async () => {
  try {
    // 这里需要从后端获取用户详情，暂时使用模拟数据
    // const user = await getUserById(userId);
    // userInfo.value = user;
    // userAvatar.value = user.avatar_url || '';
    
    // 模拟数据
    userInfo.value = {
      username: userStore.username,
      email: 'user@example.com',
      role: userStore.role,
      created_at: '2026-01-01 00:00:00'
    };
  } catch (error) {
    ElMessage.error('获取用户信息失败');
    console.error('获取用户信息失败:', error);
  }
};

const handleAvatarUpload = () => {
  uploadDialogVisible.value = true;
};

const handleAvatarChange = (file: any) => {
  if (file.raw) {
    selectedFile.value = file.raw;
    tempAvatar.value = URL.createObjectURL(file.raw);
  }
};

const handleAvatarSubmit = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请选择图片');
    return;
  }

  const loading = ElLoading.service({
    lock: true,
    text: '上传中...',
    background: 'rgba(0, 0, 0, 0.7)'
  });

  try {
    const formData = new FormData();
    formData.append('avatar', selectedFile.value);
    
    // 调用后端的头像上传接口
    const response = await uploadAvatar(formData);
    userStore.updateAvatar(response.avatar_url);
    
    ElMessage.success('头像上传成功');
    uploadDialogVisible.value = false;
    tempAvatar.value = '';
    selectedFile.value = null;
  } catch (error) {
    ElMessage.error('头像上传失败');
    console.error('头像上传失败:', error);
  } finally {
    loading.close();
  }
};

const handleSave = async () => {
  try {
    // 这里需要调用后端的更新用户信息接口
    // await updateUser(userId, userInfo.value);
    
    // 模拟保存成功
    ElMessage.success('保存成功');
  } catch (error) {
    ElMessage.error('保存失败');
    console.error('保存用户信息失败:', error);
  }
};

const handleCancel = () => {
  router.back();
};

onMounted(() => {
  loadUserInfo();
});
</script>

<style scoped>
.profile-page {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.profile-content {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.avatar-section {
  margin-bottom: 30px;
}

.avatar-container {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.avatar {
  margin-bottom: 15px;
  border: 3px solid #409EFF;
}

.change-avatar-btn {
  margin-top: 10px;
}

.info-section {
  width: 100%;
  max-width: 500px;
}

.avatar-uploader {
  display: flex;
  justify-content: center;
  margin: 20px 0;
}

.avatar-preview {
  width: 200px;
  height: 200px;
  border-radius: 50%;
  object-fit: cover;
}

.avatar-display {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
}

.form-avatar {
  border: 2px solid #409EFF;
}

.avatar-hint {
  font-size: 12px;
  color: #999;
}

.dialog-footer {
  width: 100%;
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 768px) {
  .profile-content {
    padding: 0 10px;
  }

  .info-section {
    width: 100%;
  }
}
</style>