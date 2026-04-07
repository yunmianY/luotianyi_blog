<template>
  <div class="user-editor">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>{{ isEdit ? '编辑用户' : '创建用户' }}</span>
        </div>
      </template>

      <el-form :model="form" label-width="100px" :rules="rules" ref="formRef">
        <el-form-item label="用户名" prop="username" required>
          <el-input v-model="(form as UserCreate).username" placeholder="请输入用户名" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email" required>
          <el-input v-model="form.email" type="email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="密码" :prop="isEdit ? 'password' : 'password'" :required="!isEdit">
          <el-input v-model="form.password" type="password" placeholder="{{ isEdit ? '留空表示不修改密码' : '请输入密码' }}" />
        </el-form-item>
        <el-form-item label="角色" prop="role" required>
          <el-select v-model="form.role" placeholder="请选择角色">
            <el-option label="管理员" value="admin" />
            <el-option label="编辑" value="editor" />
            <el-option label="普通用户" value="user" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSave">保存</el-button>
          <el-button @click="handleCancel">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage, ElLoading } from 'element-plus';
import { getUserById, createUser, updateUser } from '@/api/auth';
import type { UserCreate, UserUpdate } from '@/api/auth';

const route = useRoute();
const router = useRouter();
const formRef = ref();
const isEdit = computed(() => {
  const id = route.params.id;
  return id && id !== 'create';
});

const form = ref<UserCreate | UserUpdate>({
  username: '',
  email: '',
  password: '',
  role: 'user'
});

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度在 3-50 之间', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { 
      required: !isEdit.value, 
      message: '请输入密码', 
      trigger: 'blur' 
    },
    { 
      min: 6, 
      message: '密码长度至少 6 位', 
      trigger: 'blur',
      required: false
    }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ]
};

const loadUser = async () => {
  if (!isEdit.value) return;
  
  const id = parseInt(route.params.id as string);
  const loading = ElLoading.service({
    lock: true,
    text: '加载中...',
    background: 'rgba(0, 0, 0, 0.7)'
  });
  
  try {
    const user = await getUserById(id);
    form.value = {
      username: user.username,
      email: user.email,
      role: user.role
    };
  } catch (error) {
    ElMessage.error('加载用户信息失败');
    console.error('加载用户信息失败:', error);
  } finally {
    loading.close();
  }
};

const handleSave = async () => {
  if (!formRef.value) return;
  
  try {
    await formRef.value.validate();
    
    const loading = ElLoading.service({
      lock: true,
      text: '保存中...',
      background: 'rgba(0, 0, 0, 0.7)'
    });
    
    if (isEdit.value) {
      const id = parseInt(route.params.id as string);
      // 对于编辑，只发送非空字段
      const updateData = { ...form.value };
      if (!updateData.password) {
        delete updateData.password;
      }
      await updateUser(id, updateData);
      ElMessage.success('更新成功');
    } else {
      await createUser(form.value as UserCreate);
      ElMessage.success('创建成功');
    }
    
    loading.close();
    router.push('/admin/users');
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('保存失败');
      console.error('保存用户失败:', error);
    }
  }
};

const handleCancel = () => {
  router.push('/admin/users');
};

onMounted(() => {
  loadUser();
});
</script>

<style scoped>
.user-editor {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>