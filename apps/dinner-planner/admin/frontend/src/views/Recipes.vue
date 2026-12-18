<template>
  <div class="recipes">
    <div class="page-header">
      <h2>菜品管理</h2>
      <div>
        <el-select
          v-model="filters.userId"
          placeholder="选择要管理的用户"
          style="width: 200px; margin-right: 10px;"
          @change="onUserFilterChange"
        >
          <el-option
            v-for="user in allUsers"
            :key="user.id"
            :label="`${user.username} (${user.nickname})`"
            :value="user.id"
          />
        </el-select>
        <el-button type="primary" @click="showCreateDialog = true" :disabled="!filters.userId">
          新增菜品
        </el-button>
        <el-button @click="refreshRecipes" :loading="loading">
          刷新列表
        </el-button>
      </div>
    </div>

    <!-- 搜索筛选 -->
    <el-card class="filter-card" shadow="never">
      <el-form :inline="true" :model="filters">
        <el-form-item label="菜品名称">
          <el-input
            v-model="filters.name"
            placeholder="输入菜品名称"
            clearable
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item label="菜系">
          <el-select
            v-model="filters.cuisine"
            placeholder="选择菜系"
            clearable
            style="width: 120px"
          >
            <el-option label="川菜" value="川菜" />
            <el-option label="粤菜" value="粤菜" />
            <el-option label="鲁菜" value="鲁菜" />
            <el-option label="家常菜" value="家常菜" />
            <el-option label="湘菜" value="湘菜" />
            <el-option label="苏菜" value="苏菜" />
            <el-option label="浙菜" value="浙菜" />
          </el-select>
        </el-form-item>
        <el-form-item label="口味">
          <el-select
            v-model="filters.taste"
            placeholder="选择口味"
            clearable
            style="width: 120px"
          >
            <el-option label="清淡" value="清淡" />
            <el-option label="麻辣" value="麻辣" />
            <el-option label="酸甜" value="酸甜" />
            <el-option label="咸鲜" value="咸鲜" />
            <el-option label="酸辣" value="酸辣" />
          </el-select>
        </el-form-item>
        <el-form-item label="所属用户">
          <el-select
            v-model="filters.userId"
            placeholder="选择用户"
            clearable
            filterable
            style="width: 200px"
          >
            <el-option
              v-for="user in allUsers"
              :key="user.id"
              :label="`${user.username} (${user.nickname})`"
              :value="user.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="searchRecipes">搜索</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 菜品列表 -->
    <el-card>
      <template #header>
        <div class="table-header">
          <span>
            菜品列表
            <span v-if="currentUserFilter">(筛选用户: {{ currentUserFilter }})</span>
            (共 {{ total }} 个菜品)
          </span>
        </div>
      </template>

      <el-table
        :data="recipes"
        style="width: 100%"
        :loading="loading"
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="菜品名称" width="150" />
        <el-table-column label="创建者" width="120">
          <template #default="scope">
            <span>{{ scope.row.username }}<br><small style="color: #666;">({{ scope.row.nickname }})</small></span>
          </template>
        </el-table-column>
        <el-table-column prop="cuisine" label="菜系" width="100" />
        <el-table-column prop="taste" label="口味" width="100" />
        <el-table-column prop="difficulty" label="难度" width="80" />
        <el-table-column prop="cookTime" label="烹饪时间(分)" width="120" />
        <el-table-column label="食材" width="200">
          <template #default="scope">
            <el-tag
              v-for="ingredient in scope.row.ingredients.slice(0, 3)"
              :key="ingredient"
              size="small"
              style="margin: 2px"
            >
              {{ ingredient }}
            </el-tag>
            <span v-if="scope.row.ingredients.length > 3">...</span>
          </template>
        </el-table-column>
        <el-table-column label="营养信息" width="150">
          <template #default="scope">
            <div class="nutrition-info">
              <small>热量: {{ scope.row.nutrition.calorie }}kcal</small><br>
              <small>蛋白: {{ scope.row.nutrition.protein }}g</small>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="username" label="创建者" width="100" />
        <el-table-column prop="createdAt" label="创建时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="150">
          <template #default="scope">
            <el-button
              type="primary"
              size="small"
              @click="editRecipe(scope.row)"
            >
              编辑
            </el-button>
            <el-button
              type="danger"
              size="small"
              @click="deleteRecipe(scope.row)"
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

    <!-- 新增/编辑菜品对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="700px"
    >
      <el-form
        ref="recipeFormRef"
        :model="recipeForm"
        :rules="recipeRules"
        label-width="100px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="菜品名称" prop="name">
              <el-input v-model="recipeForm.name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="菜系" prop="cuisine">
              <el-select v-model="recipeForm.cuisine" style="width: 100%">
                <el-option label="川菜" value="川菜" />
                <el-option label="粤菜" value="粤菜" />
                <el-option label="鲁菜" value="鲁菜" />
                <el-option label="家常菜" value="家常菜" />
                <el-option label="湘菜" value="湘菜" />
                <el-option label="苏菜" value="苏菜" />
                <el-option label="浙菜" value="浙菜" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="口味" prop="taste">
              <el-select v-model="recipeForm.taste" style="width: 100%">
                <el-option label="清淡" value="清淡" />
                <el-option label="麻辣" value="麻辣" />
                <el-option label="酸甜" value="酸甜" />
                <el-option label="咸鲜" value="咸鲜" />
                <el-option label="酸辣" value="酸辣" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="难度" prop="difficulty">
              <el-select v-model="recipeForm.difficulty" style="width: 100%">
                <el-option label="简单" value="简单" />
                <el-option label="中等" value="中等" />
                <el-option label="困难" value="困难" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="烹饪时间(分)" prop="cookTime">
              <el-input-number
                v-model="recipeForm.cookTime"
                :min="1"
                :max="300"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="创建者" prop="userId">
              <el-select
                v-model="recipeForm.userId"
                placeholder="选择用户"
                style="width: 100%"
                :disabled="isEdit"
              >
                <el-option
                  v-for="user in users"
                  :key="user.id"
                  :label="`${user.username} (${user.nickname})`"
                  :value="user.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="食材" prop="ingredients">
          <el-input
            v-model="ingredientsText"
            type="textarea"
            :rows="3"
            placeholder="输入食材，用逗号分隔，例如：鸡胸肉,花生,干辣椒"
          />
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="热量(kcal)" prop="calorie">
              <el-input-number
                v-model="nutritionForm.calorie"
                :min="0"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="蛋白质(g)" prop="protein">
              <el-input-number
                v-model="nutritionForm.protein"
                :min="0"
                :precision="1"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="脂肪(g)" prop="fat">
              <el-input-number
                v-model="nutritionForm.fat"
                :min="0"
                :precision="1"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="碳水化合物(g)" prop="carbohydrate">
          <el-input-number
            v-model="nutritionForm.carbohydrate"
            :min="0"
            :precision="1"
            style="width: 200px"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveRecipe" :loading="saving">
          {{ isEdit ? '保存' : '创建' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { recipeAPI, userAPI } from '../services/api'

export default {
  name: 'Recipes',
  data() {
    return {
      recipes: [],
      users: [],
      allUsers: [],
      loading: false,
      saving: false,
      total: 0,
      currentPage: 1,
      pageSize: 20,
      filters: {
        name: '',
        cuisine: '',
        taste: '',
        userId: null
      },
      dialogVisible: false,
      showCreateDialog: false,
      isEdit: false,
      recipeForm: {
        id: null,
        userId: null,
        name: '',
        cuisine: '',
        taste: '',
        difficulty: '',
        cookTime: null,
        ingredients: [],
        nutrition: {}
      },
      nutritionForm: {
        calorie: 0,
        protein: 0,
        fat: 0,
        carbohydrate: 0
      },
      recipeRules: {
        name: [
          { required: true, message: '请输入菜品名称', trigger: 'blur' }
        ],
        cuisine: [
          { required: true, message: '请选择菜系', trigger: 'change' }
        ],
        taste: [
          { required: true, message: '请选择口味', trigger: 'change' }
        ],
        difficulty: [
          { required: true, message: '请选择难度', trigger: 'change' }
        ],
        cookTime: [
          { required: true, message: '请输入烹饪时间', trigger: 'blur' }
        ],
        userId: [
          { required: true, message: '请选择创建者', trigger: 'change' }
        ]
      }
    }
  },
  computed: {
    dialogTitle() {
      return this.isEdit ? '编辑菜品' : '新增菜品'
    },
    ingredientsText: {
      get() {
        return this.recipeForm.ingredients.join(', ')
      },
      set(value) {
        this.recipeForm.ingredients = value.split(',').map(item => item.trim()).filter(item => item)
      }
    },
    currentUserFilter() {
      if (this.filters.userId) {
        const user = this.allUsers.find(u => u.id === this.filters.userId)
        return user ? `${user.username} (${user.nickname})` : ''
      }
      return null
    }
  },
  mounted() {
    this.loadRecipes()
    this.loadUsers()
    this.loadAllUsers()
  },
  watch: {
    showCreateDialog(val) {
      if (val) {
        this.resetForm()
        // 自动设置当前筛选的用户
        if (this.filters.userId) {
          this.recipeForm.userId = this.filters.userId
        }
        this.isEdit = false
        this.dialogVisible = true
        this.showCreateDialog = false
      }
    }
  },
  methods: {
    async loadRecipes() {
      this.loading = true
      try {
        const params = {
          page: this.currentPage,
          per_page: this.pageSize,
          ...this.filters
        }

        const response = await recipeAPI.getRecipes(params)
        if (response.data.success) {
          this.recipes = response.data.data
          this.total = response.data.total
        }
      } catch (error) {
        this.$message.error('获取菜品列表失败')
        console.error('Load recipes error:', error)
      } finally {
        this.loading = false
      }
    },

    async loadUsers() {
      try {
        const response = await userAPI.getUsers({ per_page: 1000 })
        if (response.data.success) {
          this.users = response.data.data
        }
      } catch (error) {
        console.error('Load users error:', error)
      }
    },

    async loadAllUsers() {
      try {
        const response = await userAPI.getUsers({ per_page: 10000 }) // 获取所有用户
        if (response.data.success) {
          this.allUsers = response.data.data
        }
      } catch (error) {
        console.error('Load all users error:', error)
      }
    },

    async refreshRecipes() {
      await this.loadRecipes()
      this.$message.success('菜品列表已刷新')
    },

    searchRecipes() {
      this.currentPage = 1
      this.loadRecipes()
    },

    resetFilters() {
      this.filters = {
        name: '',
        cuisine: '',
        taste: '',
        userId: null
      }
      this.currentPage = 1
      this.loadRecipes()
    },

    handleSizeChange(val) {
      this.pageSize = val
      this.currentPage = 1
      this.loadRecipes()
    },

    handleCurrentChange(val) {
      this.currentPage = val
      this.loadRecipes()
    },

    onUserFilterChange() {
      this.currentPage = 1
      this.loadRecipes()
    },

    editRecipe(recipe) {
      this.recipeForm = {
        id: recipe.id,
        userId: recipe.userId,
        name: recipe.name,
        cuisine: recipe.cuisine,
        taste: recipe.taste,
        difficulty: recipe.difficulty,
        cookTime: recipe.cookTime,
        ingredients: [...recipe.ingredients],
        nutrition: { ...recipe.nutrition }
      }
      this.nutritionForm = { ...recipe.nutrition }
      this.isEdit = true
      this.dialogVisible = true
    },

    resetForm() {
      this.recipeForm = {
        id: null,
        userId: null,
        name: '',
        cuisine: '',
        taste: '',
        difficulty: '',
        cookTime: null,
        ingredients: [],
        nutrition: {}
      }
      this.nutritionForm = {
        calorie: 0,
        protein: 0,
        fat: 0,
        carbohydrate: 0
      }
      if (this.$refs.recipeFormRef) {
        this.$refs.recipeFormRef.resetFields()
      }
    },

    async saveRecipe() {
      try {
        await this.$refs.recipeFormRef.validate()
      } catch {
        return
      }

      this.saving = true
      try {
        // 更新营养信息
        this.recipeForm.nutrition = { ...this.nutritionForm }

        let response
        if (this.isEdit) {
          response = await recipeAPI.updateRecipe(this.recipeForm.id, this.recipeForm)
        } else {
          response = await recipeAPI.createRecipe(this.recipeForm)
        }

        if (response.data.success) {
          this.$message.success(`菜品${this.isEdit ? '更新' : '创建'}成功`)
          this.dialogVisible = false
          this.loadRecipes()
        } else {
          this.$message.error(response.data.message)
        }
      } catch (error) {
        this.$message.error(`菜品${this.isEdit ? '更新' : '创建'}失败`)
        console.error('Save recipe error:', error)
      } finally {
        this.saving = false
      }
    },

    deleteRecipe(recipe) {
      this.$confirm(`确定要删除菜品 "${recipe.name}" 吗？`, '警告', {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          const response = await recipeAPI.deleteRecipe(recipe.id)
          if (response.data.success) {
            this.$message.success('菜品已删除')
            this.loadRecipes()
          } else {
            this.$message.error(response.data.message)
          }
        } catch (error) {
          this.$message.error('删除菜品失败')
          console.error('Delete recipe error:', error)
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

.nutrition-info {
  font-size: 12px;
  line-height: 1.4;
}

.pagination {
  margin-top: 20px;
  text-align: center;
}
</style>
