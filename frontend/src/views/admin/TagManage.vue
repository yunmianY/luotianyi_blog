<template>
  <div>
    <div style="margin-bottom: 20px;">
      <el-button type="primary" @click="openCreateDialog">新建标签</el-button>
    </div>

    <el-table :data="tags" border stripe>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="名称" />
      <el-table-column prop="slug" label="Slug" />
      <el-table-column prop="description" label="描述" show-overflow-tooltip />
      <el-table-column prop="created_at" label="创建时间" width="180" />
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEditDialog(row)">编辑</el-button>
          <el-button link type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新建/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="30%">
      <el-form :model="currentTag" :rules="formRules" ref="formRef" label-width="80px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="currentTag.name" placeholder="标签名称" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="currentTag.description" type="textarea" :rows="3" placeholder="可选" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitTag" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ElMessage, ElMessageBox,type FormInstance,type FormRules } from 'element-plus';
import { getTags, createTag, updateTag, deleteTag,type Tag } from '@/api/tags';

const tags = ref<Tag[]>([]);
const dialogVisible = ref(false);
const dialogTitle = ref('');
const currentTag = ref<Partial<Tag>>({});
const submitting = ref(false);
const formRef = ref<FormInstance>();

const formRules: FormRules = {
  name: [{ required: true, message: '请输入标签名称', trigger: 'blur' }],
};

const fetchTags = async () => {
  tags.value = await getTags();
};

const openCreateDialog = () => {
  dialogTitle.value = '新建标签';
  currentTag.value = {};
  dialogVisible.value = true;
};

const openEditDialog = (tag: Tag) => {
  dialogTitle.value = '编辑标签';
  currentTag.value = { ...tag };
  dialogVisible.value = true;
};

const submitTag = async () => {
  if (!formRef.value) return;
  await formRef.value.validate();
  submitting.value = true;
  try {
    if (currentTag.value.id) {
      await updateTag(currentTag.value.id, {
        name: currentTag.value.name,
        description: currentTag.value.description,
      });
      ElMessage.success('更新成功');
    } else {
      await createTag({
        name: currentTag.value.name!,
        description: currentTag.value.description,
      });
      ElMessage.success('创建成功');
    }
    dialogVisible.value = false;
    await fetchTags();
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '操作失败');
  } finally {
    submitting.value = false;
  }
};

const handleDelete = async (id: number) => {
  await ElMessageBox.confirm('确定删除该标签吗？删除后将从所有文章中解除关联。', '提示', {
    type: 'warning',
  });
  await deleteTag(id);
  ElMessage.success('删除成功');
  await fetchTags();
};

onMounted(fetchTags);
</script>