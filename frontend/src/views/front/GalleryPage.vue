<template>
  <div class="gallery-page">
    <h1>图库</h1>
    
    <!-- 分类标签 -->
    <div class="cate">
      <a 
        v-for="(category, index) in categories" 
        :key="index"
        :class="{ active: activeCategory === category.key }"
        @click="setActiveCategory(category.key)"
      >
        <span>{{ category.name }}</span>
      </a>
    </div>
    
    <!-- 空状态提示 -->
    <el-empty v-if="images.length === 0 && !loading" description="暂无图片" />
    
    <!-- 加载中 -->
    <el-skeleton v-if="loading" :rows="6" animated />
    
    <div v-else class="item-all">
      <div 
        v-for="(row, rowIndex) in imageRows" 
        :key="rowIndex" 
        class="item"
      >
        <a 
          v-for="(img, imgIndex) in row" 
          :key="img.id"
          :class="{ 'b-img': isBigImage(rowIndex, imgIndex) }"
          class="image-link"
        >
          <el-image 
            :src="img.image_url" 
            fit="cover" 
            :preview-src-list="[img.image_url]" 
            :preview-teleported="true"
          />
          <h3 class="clamp1">{{ img.description || '无描述' }}</h3>
          <div class="artist">{{ img.artist || '未知' }}</div>
          <div class="like-btn" @click.stop="like(img.id)">
            <span :class="{ loading: likeLoading[img.id] }">
              ❤️ {{ img.likes }}
            </span>
          </div>
        </a>
      </div>
    </div>
    
    <!-- 分页 -->
    <el-pagination
      v-if="total > 0"
      v-model:current-page="page"
      :total="total"
      :page-size="size"
      :page-sizes="[10, 20, 30]"
      layout="total, sizes, prev, pager, next, jumper"
      @current-change="handlePageChange"
      @size-change="handleSizeChange"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive, computed } from 'vue';
import { getGallery, likeImage } from '@/api/gallery';
import type { GalleryItem } from '@/api/gallery';
import { ElMessage, ElNotification } from 'element-plus';

// ========== 状态管理 ==========
const images = ref<GalleryItem[]>([]);
const page = ref(1);
const total = ref(0);
const size = ref(10);
const loading = ref(false);
const likeLoading = reactive<Record<number, boolean>>({});
const activeCategory = ref('latest');

// 分类列表
const categories = [
  { key: 'latest', name: '最新发帖' },
  { key: 'latest-reply', name: '最新回复' },
  { key: 'hot', name: '热门' }
];

// 计算图片行
const imageRows = computed(() => {
  const rows: GalleryItem[][] = [];
  let currentRow: GalleryItem[] = [];
  
  for (let i = 0; i < images.value.length; i++) {
    currentRow.push(images.value[i]);
    
    if (currentRow.length === 5) {
      rows.push(currentRow);
      currentRow = [];
    }
  }
  
  if (currentRow.length > 0) {
    rows.push(currentRow);
  }
  
  return rows;
});

// 判断是否为大图片
const isBigImage = (rowIndex: number, imgIndex: number) => {
  if (rowIndex % 2 === 0) {
    return imgIndex === 0;
  } else {
    return imgIndex === 4;
  }
};

// ========== 生命周期 ==========
onMounted(() => {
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
    total.value = res.length; // 临时方案，分页不准确
    
  } catch (error) {
    ElMessage.error('加载失败，请稍后重试');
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
  page.value = 1; // 重置到第一页
  fetchImages();
};

/**
 * 点赞
 */
const like = async (id: number) => {
  if (likeLoading[id]) return;
  
  likeLoading[id] = true;
  try {
    const updatedImg = await likeImage(id);
    
    // 更新当前图片
    const index = images.value.findIndex(img => img.id === id);
    if (index !== -1) {
      if (updatedImg) {
        // 后端返回更新后的数据
        images.value[index] = { ...images.value[index], ...updatedImg };
      } else {
        // 后端只返回成功，本地 +1
        images.value[index].likes += 1;
      }
    }
    
    ElNotification({
      title: '点赞成功',
      message: '感谢你的支持！',
      type: 'success',
      duration: 1500
    });
  } catch (error) {
    ElMessage.warning('点赞失败，请稍后重试');
    console.error('点赞失败:', error);
  } finally {
    likeLoading[id] = false;
  }
};

/**
 * 设置激活分类
 */
const setActiveCategory = (category: string) => {
  activeCategory.value = category;
  // 这里可以根据分类重新获取数据
  fetchImages();
};
</script>

<style scoped>
.gallery-page {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.gallery-page h1 {
  text-align: center;
  color: #333;
  margin-bottom: 30px;
}

/* 分类标签 */
.cate {
  display: flex;
  align-items: center;
  margin-bottom: 30px;
}

.cate a {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 40px;
  position: relative;
}

.cate a span {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  color: #333;
  transition: all 0.3s ease;
}

.cate a:hover span {
  color: #d4bd8e;
}

.cate a.active span {
  padding: 0 15px;
  height: 40px;
  background: linear-gradient(180deg, #f8f8f8 0%, #e8e8e8 100%);
  border-radius: 20px;
}

.cate a.active::before {
  content: "";
  display: block;
  width: 23px;
  height: 40px;
  background: linear-gradient(90deg, #f8f8f8 0%, #e8e8e8 100%);
  border-radius: 20px 0 0 20px;
  position: absolute;
  left: -10px;
  top: 0;
}

.cate a.active::after {
  content: "";
  display: block;
  width: 23px;
  height: 40px;
  background: linear-gradient(90deg, #e8e8e8 0%, #f8f8f8 100%);
  border-radius: 0 20px 20px 0;
  position: absolute;
  right: -10px;
  top: 0;
}

/* 图片网格 */
.item-all {
  margin-top: 30px;
}

.item {
  display: grid;
  grid-template-columns: repeat(4, calc(25% - 15px));
  grid-template-rows: repeat(2, 194px);
  gap: 20px;
  margin-bottom: 20px;
}

.image-link {
  display: block;
  overflow: hidden;
  border: #999 1px solid;
  border-radius: 0 20px 0 20px;
  transition: all 0.4s ease;
  position: relative;
}

.image-link:hover {
  border: #e1b066 1px solid;
  box-shadow: inset 0 0 8px #e1b066, 0 0 8px #e1b066;
}

.image-link .el-image {
  width: 100%;
  height: 100%;
  transition: transform 0.4s ease;
}

.image-link:hover .el-image {
  transform: scale(1.1);
}

.image-link.b-img {
  grid-column: 1 / 3;
  grid-row: 1 / 3;
}

.item:nth-of-type(even) .image-link.b-img {
  grid-column: 3 / 5;
}

.image-link h3 {
  position: absolute;
  left: 0;
  bottom: 30px;
  width: 100%;
  height: 40px;
  line-height: 40px;
  text-align: center;
  background: linear-gradient(180deg, rgba(0, 0, 0, 0) 0%, rgba(0, 0, 0, 0.7) 100%);
  color: white;
  font-size: 14px;
  font-weight: normal;
  padding: 0 10px;
  transition: all 0.4s ease;
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.image-link:hover h3 {
  color: #d4bd8e;
}

.image-link .artist {
  position: absolute;
  left: 0;
  bottom: 10px;
  width: 100%;
  text-align: center;
  color: rgba(255, 255, 255, 0.8);
  font-size: 12px;
  transition: all 0.4s ease;
}

.image-link:hover .artist {
  color: #d4bd8e;
}

.image-link .like-btn {
  position: absolute;
  top: 10px;
  right: 10px;
  background: rgba(0, 0, 0, 0.5);
  color: white;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.4s ease;
}

.image-link:hover .like-btn {
  background: rgba(225, 176, 102, 0.8);
}

.image-link .like-btn .loading {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 分页 */
:deep(.el-pagination) {
  margin-top: 40px;
  justify-content: center;
}

/* 单行截断 */
.clamp1 {
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
