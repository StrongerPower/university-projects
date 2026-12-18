<template>
  <div class="meals">
    <div class="page-header">
      <h2>菜单历史管理</h2>
      <el-button @click="refreshMeals" :loading="loading">
        刷新列表
      </el-button>
    </div>

    <!-- 搜索筛选 -->
    <el-card class="filter-card" shadow="never">
      <el-form :inline="true" :model="filters">
        <el-form-item label="菜单名称">
          <el-input
            v-model="filters.mealName"
            placeholder="输入菜单名称"
            clearable
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item label="用户名">
          <el-input
            v-model="filters.username"
            placeholder="输入用户名"
            clearable
            style="width: 150px"
          />
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 300px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="searchMeals">搜索</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 菜单历史列表 -->
    <el-card>
      <template #header>
        <div class="table-header">
          <span>菜单历史列表 (共 {{ total }} 个记录)</span>
        </div>
      </template>

      <el-table
        :data="meals"
        style="width: 100%"
        :loading="loading"
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="mealName" label="菜单名称" width="150" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column label="菜品数量" width="100">
          <template #default="scope">
            <el-tag type="success">{{ scope.row.recipes.length }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="食材列表" width="250">
          <template #default="scope">
            <div class="ingredients-list">
              <el-tag
                v-for="ingredient in scope.row.ingredients.slice(0, 5)"
                :key="ingredient"
                size="small"
                style="margin: 2px"
              >
                {{ ingredient }}
              </el-tag>
              <span v-if="scope.row.ingredients.length > 5">
                +{{ scope.row.ingredients.length - 5 }}个食材
              </span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="120">
          <template #default="scope">
            <el-button
              type="info"
              size="small"
              @click="viewMealDetail(scope.row)"
            >
              详情
            </el-button>
            <el-button
              type="danger"
              size="small"
              @click="deleteMeal(scope.row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 菜单详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="菜单详情"
      width="800px"
    >
      <div v-if="currentMeal">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="菜单名称">
            {{ currentMeal.mealName }}
          </el-descriptions-item>
          <el-descriptions-item label="创建用户">
            {{ currentMeal.username }} ({{ currentMeal.nickname }})
          </el-descriptions-item>
          <el-descriptions-item label="菜品数量">
            {{ currentMeal.recipes.length }} 个
          </el-descriptions-item>
          <el-descriptions-item label="食材总数">
            {{ currentMeal.ingredients.length }} 个
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            {{ formatDate(currentMeal.createdAt) }}
          </el-descriptions-item>
        </el-descriptions>

        <el-divider>菜品列表</el-divider>
        <el-table :data="currentMeal.recipes" stripe style="width: 100%">
          <el-table-column prop="name" label="菜品名称" />
          <el-table-column prop="cuisine" label="菜系" width="100" />
          <el-table-column prop="taste" label="口味" width="100" />
          <el-table-column prop="cookTime" label="烹饪时间(分)" width="120" />
        </el-table>

        <el-divider>所有食材</el-divider>
        <div class="ingredients-display">
          <el-tag
            v-for="ingredient in currentMeal.ingredients"
            :key="ingredient"
            style="margin: 5px"
          >
            {{ ingredient }}
          </el-tag>
        </div>

        <el-divider>最终选择食材</el-divider>
        <div class="ingredients-display">
          <el-tag
            v-for="ingredient in currentMeal.selectedIngredients"
            :key="ingredient"
            type="success"
            style="margin: 5px"
          >
            {{ ingredient }}
          </el-tag>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { mealAPI, userAPI } from '../services/api'

export default {
  name: 'Meals',
  data() {
    return {
      meals: [],
      loading: false,
      total: 0,
      currentPage: 1,
      pageSize: 20,
      filters: {
        mealName: '',
        username: ''
      },
      dateRange: [],
      detailDialogVisible: false,
      currentMeal: null
    }
  },
  mounted() {
    this.loadMeals()
  },
  methods: {
    async loadMeals() {
      this.loading = true
      try {
        const params = {
          page: this.currentPage,
          per_page: this.pageSize,
          ...this.filters
        }

        if (this.dateRange && this.dateRange.length === 2) {
          params.start_date = this.dateRange[0]
          params.end_date = this.dateRange[1]
        }

        const response = await mealAPI.getMeals(params)
        if (response.data.success) {
          this.meals = response.data.data
          this.total = response.data.total
        }
      } catch (error) {
        this.$message.error('获取菜单历史失败')
        console.error('Load meals error:', error)
      } finally {
        this.loading = false
      }
    },

    async refreshMeals() {
      await this.loadMeals()
      this.$message.success('菜单历史已刷新')
    },

    searchMeals() {
      this.currentPage = 1
      this.loadMeals()
    },

    resetFilters() {
      this.filters = {
        mealName: '',
        username: ''
      }
      this.dateRange = []
      this.currentPage = 1
      this.loadMeals()
    },

    handleSizeChange(val) {
      this.pageSize = val
      this.currentPage = 1
      this.loadMeals()
    },

    handleCurrentChange(val) {
      this.currentPage = val
      this.loadMeals()
    },

    viewMealDetail(meal) {
      this.currentMeal = meal
      this.detailDialogVisible = true
    },

    deleteMeal(meal) {
      this.$confirm(`确定要删除菜单历史 "${meal.mealName}" 吗？`, '警告', {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          const response = await mealAPI.deleteMeal(meal.id)
          if (response.data.success) {
            this.$message.success('菜单历史已删除')
            this.loadMeals()
          } else {
            this.$message.error(response.data.message)
          }
        } catch (error) {
          this.$message.error('删除菜单历史失败')
          console.error('Delete meal error:', error)
        }
      }).catch(() => {
        // 用户取消删除
      })
    },

    formatDate(dateString) {
      return new Date(dateString).toLocaleString('zh-CN')
    }
  }
}
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.filter-card {
  margin-bottom: 20px;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.ingredients-list {
  max-height: 60px;
  overflow-y: auto;
}

.ingredients-display {
  display: flex;
  flex-wrap: wrap;
  max-height: 150px;
  overflow-y: auto;
}

.pagination {
  margin-top: 20px;
  text-align: center;
}
</style>
