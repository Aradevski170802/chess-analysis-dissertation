<template>
    <div class="dashboard">
        <div class="header">
            <h1>♟️ Dashboard</h1>
            <button @click="handleLogout" class="logout-btn">Logout</button>
        </div>

        <div class="container">
            <!-- Profile -->
            <div v-if="userInfo" class="profile">
                <img v-if="userInfo.avatar" :src="userInfo.avatar" :alt="userInfo.username" class="avatar">
                <div>
                    <h2>{{ userInfo.username }} {{ userInfo.title ? `(${userInfo.title})` : '' }}</h2>
                    <p>👥 {{ userInfo.followers }} followers</p>
                </div>
            </div>

            <!-- Ratings -->
            <div v-if="ratings" class="ratings">
                <h3>📊 Ratings</h3>
                <div class="rating-grid">
                    <div v-for="(data, mode) in ratings" :key="mode" class="rating-item">
                        <strong>{{ mode.toUpperCase() }}</strong>
                        <div class="rating-value">{{ data.rating }}</div>
                    </div>
                </div>
            </div>

            <!-- Games -->
            <div class="games">
                <h3>🎮 Last 10 Games</h3>

                <div v-if="loading" class="loading">Loading games...</div>

                <table v-else-if="games.length > 0" class="games-table">
                    <thead>
                        <tr>
                            <th>#</th>
                            <th>Date</th>
                            <th>White vs Black</th>
                            <th>Result</th>
                            <th>Type</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-for="(game, index) in games" :key="index" @click="openGame(game)" class="clickable-row">
                            <td>{{ index + 1 }}</td>
                            <td>{{ formatDate(game.end_time) }}</td>
                            <td>
                                <span :class="{ bold: isMe(game.white.username) }">
                                    {{ game.white.username }} ({{ game.white.rating }})
                                </span>
                                vs
                                <span :class="{ bold: isMe(game.black.username) }">
                                    {{ game.black.username }} ({{ game.black.rating }})
                                </span>
                            </td>
                            <td>{{ formatResult(game) }}</td>
                            <td>{{ game.time_class }}</td>
                            <td class="action-cell">
                                <button @click.stop="openAnalysis(game)" class="analyze-btn">Analyze</button>
                            </td>
                        </tr>
                    </tbody>
                </table>

                <div v-else class="no-games">No games found</div>
            </div>
        </div>

        <!-- Game Viewer Modal - IMPORTANT: Must be outside container -->
        <GameViewer v-if="showGameViewer && selectedGame" :game="selectedGame" :visible="showGameViewer"
            @close="closeGameViewer" />
    </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'
import GameViewer from './GameViewer.vue'

interface UserInfo {
    username: string
    title?: string
    followers: number
    avatar?: string
    country?: string
    status?: string
}

interface Rating {
    rating: number
    record?: any
}

interface Game {
    end_time: number
    white: {
        username: string
        rating: number
        result: string
    }
    black: {
        username: string
        rating: number
        result: string
    }
    time_class: string
    eco?: string
    pgn?: string
}

const router = useRouter()
const userInfo = ref<UserInfo | null>(null)
const ratings = ref<Record<string, Rating> | null>(null)
const games = ref<Game[]>([])
const loading = ref(false)
const showGameViewer = ref(false)
const selectedGame = ref<Game | null>(null)

const API_URL = 'http://localhost:8000/api'

const getToken = () => localStorage.getItem('session_token')
const getUsername = () => localStorage.getItem('username')

const fetchUserInfo = async () => {
    try {
        const response = await axios.get(`${API_URL}/auth/me?session_token=${getToken()}`)
        userInfo.value = response.data.user_data
    } catch (err) {
        router.push('/login')
    }
}

const fetchRatings = async () => {
    try {
        const response = await axios.get(`${API_URL}/games/my-stats?session_token=${getToken()}`)
        ratings.value = response.data.ratings
    } catch (err) {
        console.error(err)
    }
}

const fetchGames = async () => {
    loading.value = true
    try {
        const response = await axios.get(`${API_URL}/games/my-games?session_token=${getToken()}&limit=10`)
        games.value = response.data.games
    } catch (err) {
        console.error(err)
    } finally {
        loading.value = false
    }
}

const handleLogout = () => {
    localStorage.removeItem('session_token')
    localStorage.removeItem('username')
    router.push('/login')
}

const openGame = (game: Game) => {
    console.log('Opening game:', game)
    selectedGame.value = game
    showGameViewer.value = true
}

const closeGameViewer = () => {
    console.log('Closing game viewer')
    showGameViewer.value = false
    selectedGame.value = null
}

const formatDate = (timestamp: number) => {
    return new Date(timestamp * 1000).toLocaleString()
}

const formatResult = (game: Game) => {
    if (game.white.result === 'win') return '1-0'
    if (game.black.result === 'win') return '0-1'
    return '½-½'
}

const isMe = (username: string) => {
    return username === getUsername()
}

onMounted(async () => {
    const token = getToken()
    if (!token) {
        router.push('/login')
        return
    }

    await Promise.all([fetchUserInfo(), fetchRatings(), fetchGames()])
})
const openAnalysis = (game: Game) => {
    router.push({
        path: '/analysis',
        query: { game: JSON.stringify(game) }
    })
}

</script>

<style scoped>
.dashboard {
    min-height: 100vh;
    background: #f5f5f5;
}

.header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.header h1 {
    margin: 0;
}

.logout-btn {
    padding: 8px 16px;
    background: rgba(255, 255, 255, 0.2);
    color: white;
    border: 1px solid white;
    border-radius: 6px;
    cursor: pointer;
    font-weight: 600;
    transition: background 0.3s;
}

.logout-btn:hover {
    background: rgba(255, 255, 255, 0.3);
}

.container {
    max-width: 1000px;
    margin: 0 auto;
    padding: 20px;
}

.profile,
.ratings,
.games {
    background: white;
    padding: 20px;
    margin-bottom: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.profile {
    display: flex;
    gap: 20px;
    align-items: center;
}

.avatar {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    object-fit: cover;
}

.profile h2 {
    margin: 0;
}

.profile p {
    margin: 5px 0 0 0;
}

.rating-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 15px;
    margin-top: 15px;
}

.rating-item {
    padding: 15px;
    background: #f9f9f9;
    border-left: 4px solid #667eea;
    border-radius: 6px;
    text-align: center;
}

.rating-value {
    font-size: 28px;
    font-weight: bold;
    color: #667eea;
    margin-top: 10px;
}

.games h3 {
    margin-top: 0;
}

.games-table {
    width: 100%;
    border-collapse: collapse;
}

.games-table th,
.games-table td {
    padding: 12px;
    text-align: left;
    border-bottom: 1px solid #e0e0e0;
}

.games-table thead {
    background: #667eea;
    color: white;
}

.games-table tbody tr:hover {
    background: #f9f9f9;
}

.clickable-row {
    cursor: pointer;
    transition: background-color 0.2s;
}

.clickable-row:hover {
    background: #e3f2fd;
}

.bold {
    font-weight: bold;
    color: #667eea;
}

.loading,
.no-games {
    text-align: center;
    padding: 40px;
    color: #666;
}
</style>
