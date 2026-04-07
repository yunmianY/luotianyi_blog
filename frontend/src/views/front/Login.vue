<template>
  <div class="page-login">
    <div class="login-box">
      <div class="img">
        <span>登录</span>
      </div>

      <el-form :model="form" :rules="rules" ref="formRef">
        <el-form-item prop="username">
          <el-input v-model="form.username" placeholder="用户名" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input v-model="form.password" type="password" placeholder="密码" show-password />
        </el-form-item>
        <el-form-item>
          <label>
            <input type="checkbox" v-model="agree">
            已阅读并同意
            <span>《用户协议》</span>
            <span>《隐私政策》</span>
          </label>
        </el-form-item>
        <el-form-item>
          <el-button @click="handleLogin" :loading="loading" style="width:100%">登录</el-button>
        </el-form-item>
        <div class="other">
          <a href="javascript:;">忘记密码</a>
          <a href="javascript:;">遇到问题</a>
        </div>
      </el-form>
      <div class="extra">
        <router-link to="/register">还没有账号？立即注册</router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue';
import { ElMessage,type FormInstance,type FormRules } from 'element-plus';
import { useRouter } from 'vue-router';
import { useUserStore } from '@/stores/user';

const router = useRouter();
const userStore = useUserStore();
const formRef = ref<FormInstance>();
const loading = ref(false);
const agree = ref(false);

const form = reactive({ username: '', password: '' });
const rules: FormRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
};

const handleLogin = async () => {
  if (!formRef.value) return;
  await formRef.value.validate();
  if (!agree.value) {
    ElMessage.warning('请阅读并同意用户协议和隐私政策');
    return;
  }
  loading.value = true;
  try {
    await userStore.login(form);
    ElMessage.success('登录成功');
    router.push('/');
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '登录失败');
  } finally {
    loading.value = false;
  }
};
</script>

<style scoped>
.page-login {
  position: relative;
  width: 100%;
  height: 100vh;
  min-height: 600px;
}

.page-login > img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.login-box {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: rgb(255, 255, 255, 0.4);
  backdrop-filter: blur(15px);
  border-radius: 12px;
  padding: 24px 32px;
  width: 380px;
  transition: all 0.3s ease;
}

.login-box:hover {
  background: white;
}

.login-box .img {
  text-align: center;
  margin-bottom: 32px;
}

.login-box .img img {
  height: 42px;
}

.login-box .link {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 24px;
}

.login-box .link a {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 38px;
  font-size: 16px;
  margin-right: 72px;
  color: #98999e;
  position: relative;
  text-decoration: none;
}

.login-box .link a.active {
  color: #222224;
}

.login-box .link a:last-child {
  margin-right: 0;
}

.login-box .link a.active::after {
  content: "";
  position: absolute;
  bottom: 0;
  width: 32px;
  height: 3px;
  border-radius: 21px;
  background-color: #db9a45;
}

.login-box form > .el-form-item {
  margin-bottom: 12px;
}

.login-box form .el-input__wrapper {
  border-radius: 8px;
  border: 1px solid #d0d1d4;
  box-shadow: none !important;
  transition: all 0.3s ease;
}

.login-box form .el-input__wrapper:hover,
.login-box form .el-input__wrapper.is-focus {
  border: 1px solid #db9a45;
}

.login-box form .el-input__placeholder {
  color: #c1c1c1;
}

.login-box form label {
  display: flex;
  align-items: center;
  font-size: 13px;
  color: #98999e;
  margin-bottom: 12px;
}

.login-box form label input {
  width: 14px;
  height: 14px;
  border: 1px solid #d0d1d4;
  margin-right: 4px;
}

.login-box form label span {
  color: #db9a45;
}

.login-box form .el-button {
  width: 100%;
  height: 42px;
  border-radius: 8px;
  background: #f0f1f5;
  color: #666;
  font-size: 16px;
  margin-top: 50px;
  transition: all 0.3s ease;
  border: none;
}

.login-box form .el-button:hover {
  background: #db9a45;
  color: white;
}

.login-box .other {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 16px;
  margin-top: 32px;
  border-top: 1px solid #d0d1d4;
}

.login-box .other a {
  font-size: 14px;
  color: #98999e;
  text-decoration: none;
}

.extra {
  text-align: center;
  margin-top: 20px;
}

.extra a {
  color: #db9a45;
  text-decoration: none;
}
</style>