<template>
  <div class="container">
    <div class="header">
      <h1>🛡️ 黑名单管理系统</h1>
      <p>社交风控系统 - 屏蔽与管理不喜欢的用户</p>
    </div>

    <div class="content">
      <div class="card">
        <div class="card-header">
          <span class="card-title">👥 玩家列表</span>
          <span class="badge">{{ users.length }} 人</span>
        </div>

        <div v-if="loading" class="loading">
          加载中...
        </div>

        <div v-else class="user-list">
          <div v-for="user in users" :key="user.id" class="user-item">
            <div class="user-info">
              <div class="avatar">
                <img :src="user.avatar" :alt="user.name">
              </div>
              <div class="user-details">
                <span class="user-name">{{ user.name }}</span>
                <span class="user-id">ID: {{ user.id }}</span>
              </div>
            </div>
            <button
              class="btn"
              :class="user.is_blocked ? 'btn-unblock' : 'btn-block'"
              @click="toggleBlock(user)"
              :disabled="processing === user.id"
            >
              {{ user.is_blocked ? '取消屏蔽' : '屏蔽' }}
            </button>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <span class="card-title">🚫 我的黑名单</span>
          <span class="badge">{{ blockedUsers.length }} 人</span>
        </div>

        <div v-if="loading" class="loading">
          加载中...
        </div>

        <div v-else-if="blockedUsers.length === 0" class="empty-state">
          <div class="empty-icon">🎉</div>
          <div class="empty-text">暂无屏蔽的用户</div>
        </div>

        <div v-else class="user-list">
          <div v-for="user in blockedUsers" :key="user.id" class="user-item">
            <div class="user-info">
              <div class="avatar">
                <img :src="user.avatar" :alt="user.name">
              </div>
              <div class="user-details">
                <span class="user-name">{{ user.name }}</span>
                <span class="user-id">ID: {{ user.id }}</span>
              </div>
            </div>
            <button
              class="btn btn-unblock"
              @click="unblockUser(user)"
              :disabled="processing === user.id"
            >
              取消屏蔽
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="toast.show" class="toast" :class="toast.type">
      {{ toast.message }}
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'

const API_BASE = '/api'

const users = ref([])
const blockedIds = ref([])
const loading = ref(true)
const processing = ref(null)

const toast = ref({
  show: false,
  message: '',
  type: 'success'
})

const blockedUsers = computed(() => {
  return users.value.filter(u => u.is_blocked)
})

const showToast = (message, type = 'success') => {
  toast.value = { show: true, message, type }
  setTimeout(() => {
    toast.value.show = false
  }, 2000)
}

const fetchData = async () => {
  loading.value = true
  try {
    const [usersRes, blocksRes] = await Promise.all([
      axios.get(`${API_BASE}/users`),
      axios.get(`${API_BASE}/user/blocks`)
    ])
    users.value = usersRes.data.users
    blockedIds.value = blocksRes.data.blocked_ids
  } catch (error) {
    console.error('获取数据失败:', error)
    showToast('获取数据失败', 'error')
  } finally {
    loading.value = false
  }
}

const blockUser = async (user) => {
  processing.value = user.id
  try {
    await axios.post(`${API_BASE}/user/block`, {
      blocked_id: user.id
    })
    const userInList = users.value.find(u => u.id === user.id)
    if (userInList) {
      userInList.is_blocked = true
    }
    showToast(`已屏蔽 ${user.name}`)
  } catch (error) {
    console.error('屏蔽失败:', error)
    showToast('屏蔽失败', 'error')
  } finally {
    processing.value = null
  }
}

const unblockUser = async (user) => {
  processing.value = user.id
  try {
    await axios.post(`${API_BASE}/user/unblock`, {
      blocked_id: user.id
    })
    const userInList = users.value.find(u => u.id === user.id)
    if (userInList) {
      userInList.is_blocked = false
    }
    showToast(`已取消屏蔽 ${user.name}`)
  } catch (error) {
    console.error('取消屏蔽失败:', error)
    showToast('取消屏蔽失败', 'error')
  } finally {
    processing.value = null
  }
}

const toggleBlock = (user) => {
  if (user.is_blocked) {
    unblockUser(user)
  } else {
    blockUser(user)
  }
}

onMounted(() => {
  fetchData()
})
</script>
