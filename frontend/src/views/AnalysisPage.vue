<template>
    <div class="analysis-app">
        <!-- Top Navigation -->
        <nav class="top-nav">
            <div class="nav-left">
                <router-link to="/dashboard" class="back-link">
                    <span class="icon">←</span>
                    Dashboard
                </router-link>
            </div>
            <div class="nav-center">
                <h1 class="nav-title">Game Analysis</h1>
            </div>
            <div class="nav-right">
                <div class="game-title" v-if="gameData">
                    <span class="player">{{ gameData.white?.username }}</span>
                    <span class="vs">vs</span>
                    <span class="player">{{ gameData.black?.username }}</span>
                </div>
            </div>
        </nav>

        <!-- Main Content -->
        <div class="analysis-main">
            <!-- Left Sidebar - Game Info & Board -->
            <aside class="sidebar-left">
                <!-- Game Header Card -->
                <div class="card game-header-card" v-if="gameData">
                    <div class="game-result">
                        <div class="result-badge" :class="getResultClass()">
                            {{ gameData.white?.result === 'win' ? '1-0' : gameData.black?.result === 'win' ? '0-1' :
                            '½-½' }}
                        </div>
                    </div>

                    <div class="players-grid">
                        <div class="player-card white">
                            <div class="player-avatar">♔</div>
                            <div class="player-info">
                                <div class="player-name">{{ gameData.white?.username }}</div>
                                <div class="player-rating">{{ gameData.white?.rating }}</div>
                            </div>
                            <div class="player-result-text" :class="gameData.white?.result">
                                {{ getPlayerResult(gameData.white?.result) }}
                            </div>
                        </div>

                        <div class="player-card black">
                            <div class="player-avatar">♚</div>
                            <div class="player-info">
                                <div class="player-name">{{ gameData.black?.username }}</div>
                                <div class="player-rating">{{ gameData.black?.rating }}</div>
                            </div>
                            <div class="player-result-text" :class="gameData.black?.result">
                                {{ getPlayerResult(gameData.black?.result) }}
                            </div>
                        </div>
                    </div>

                    <div class="game-meta">
                        <div class="meta-item">
                            <span class="meta-icon">📅</span>
                            <span class="meta-text">{{ formatDate(gameData.end_time) }}</span>
                        </div>
                        <div class="meta-item">
                            <span class="meta-icon">⏱️</span>
                            <span class="meta-text">{{ gameData.time_class }}</span>
                        </div>
                        <div class="meta-item" v-if="gameData.eco">
                            <span class="meta-icon">📖</span>
                            <span class="meta-text">{{ gameData.eco }}</span>
                        </div>
                    </div>
                </div>

                <!-- Chess Board Card -->
                <div class="card board-card">
                    <div class="board-wrapper">
                        <div class="chess-board">
                            <div v-for="(piece, index) in boardSquares" :key="index" class="square"
                                :class="[squareColor(index), { highlighted: isHighlightedSquare(index) }]">
                                <div v-if="piece" class="piece"
                                    :class="piece === piece.toUpperCase() ? 'white-piece' : 'black-piece'">
                                    {{ getPieceSymbol(piece) }}
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Move Quality Badge -->
                    <div class="quality-display" v-if="currentMoveQuality">
                        <div :class="['quality-badge', currentMoveQuality]">
                            {{ getQualityIcon(currentMoveQuality) }}
                            {{ currentMoveQuality.toUpperCase() }}
                        </div>
                    </div>
                </div>
            </aside>

            <!-- Center - Analysis & Charts -->
            <main class="main-content">
                <!-- Position Analysis Card -->
                <div class="card analysis-card">
                    <div class="card-header">
                        <h3>🔍 Position Analysis</h3>
                    </div>
                    <div v-if="currentEvaluation" class="analysis-content">
                        <!-- Evaluation Bar -->
                        <div class="eval-section">
                            <div class="eval-label">Evaluation</div>
                            <div class="eval-bar-container">
                                <div class="eval-bar">
                                    <div class="eval-white" :style="{ width: evalBarWidth + '%' }"></div>
                                </div>
                                <span class="eval-value">{{ formatEval(currentEvaluation.centipawns) }}</span>
                            </div>
                        </div>

                        <!-- Key Metrics Grid -->
                        <div class="metrics-grid">
                            <div class="metric-box">
                                <div class="metric-label">Move Quality</div>
                                <div class="metric-value" :class="'quality-' + currentMoveQuality">
                                    <span class="quality-icon">{{ getQualityIcon(currentMoveQuality) }}</span>
                                    {{ currentMoveQuality.toUpperCase() }}
                                </div>
                            </div>

                            <div class="metric-box">
                                <div class="metric-label">Eval Change</div>
                                <div class="metric-value"
                                    :class="{ positive: currentEvaluation.centipawns_change > 0, negative: currentEvaluation.centipawns_change < 0 }">
                                    {{ currentEvaluation.centipawns_change > 0 ? '+' : '' }}{{
                                        (currentEvaluation.centipawns_change / 100).toFixed(2) }}
                                </div>
                            </div>

                            <div class="metric-box">
                                <div class="metric-label">Was Best?</div>
                                <div class="metric-value">
                                    <span v-if="currentEvaluation.was_best" class="badge-yes">✓ YES</span>
                                    <span v-else class="badge-no">✗ NO</span>
                                </div>
                            </div>
                        </div>

                        <!-- Top Alternatives Section -->
                        <div class="alternatives-section"
                            v-if="currentEvaluation.top_moves && currentEvaluation.top_moves.length > 0">
                            <div class="alternatives-header">
                                <h4>Top Alternatives</h4>
                            </div>
                            <div class="alternatives-list">
                                <div v-for="(alternative, index) in currentEvaluation.top_moves" :key="index"
                                    class="alternative-item"
                                    :class="{ 'is-played': alternative.move === currentEvaluation.move }">
                                    <div class="alt-rank">#{{ index + 1 }}</div>
                                    <div class="alt-move">{{ alternative.san }}</div>
                                    <div class="alt-eval" :class="{ 'is-mate': alternative.is_mate }">
                                        {{ alternative.is_mate ? 'M' : (alternative.eval / 100).toFixed(2) }}
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Move History Section -->
                <div class="card history-card">
                    <div class="card-header">
                        <h3>📈 Move History</h3>
                    </div>
                    <div class="history-list">
                        <div v-for="(move, index) in evaluations.slice(Math.max(0, currentMoveIndex - 4), currentMoveIndex + 5)"
                            :key="index" class="history-item"
                            :class="{ 'active': move.move_number === currentMoveIndex + 1 }">
                            <div class="hist-move">{{ move.move_san }}</div>
                            <div class="hist-eval" :class="move.quality">{{ formatEval(move.centipawns) }}</div>
                            <div class="hist-badge" :class="move.quality">{{ move.quality }}</div>
                        </div>
                    </div>
                </div>
            </main>

            <!-- Right Sidebar - Moves List -->
            <aside class="sidebar-right">
                <div class="card moves-card">
                    <div class="card-header sticky">
                        <h3>🎯 Moves</h3>
                        <span class="move-count">{{ evaluations.length }}</span>
                    </div>
                    <div class="moves-container">
                        <div v-for="(move, index) in evaluations" :key="index" class="move-item"
                            :class="[{ active: currentMoveIndex === index }, 'quality-' + move.quality]"
                            @click="goToMove(index)">
                            <div class="move-number">{{ move.move_number }}</div>
                            <div class="move-info">
                                <div class="move-san">{{ move.move_san }}</div>
                                <div class="move-eval">{{ formatEval(move.centipawns) }}</div>
                            </div>
                            <div class="quality-icon">{{ getQualityIcon(move.quality) }}</div>
                        </div>
                    </div>
                </div>
            </aside>
        </div>

        <!-- Bottom Controls -->
        <div class="bottom-controls">
            <button @click="firstMove" class="control-btn" :disabled="currentMoveIndex < 0" title="Start">
                <span>⏮</span>
            </button>
            <button @click="previousMove" class="control-btn" :disabled="currentMoveIndex < 0" title="Previous">
                <span>⬅</span>
            </button>

            <div class="move-counter">
                <span class="current">{{ currentMoveIndex + 1 }}</span>
                <span class="separator">/</span>
                <span class="total">{{ evaluations.length }}</span>
            </div>

            <button @click="nextMove" class="control-btn" :disabled="currentMoveIndex >= evaluations.length - 1"
                title="Next">
                <span>➜</span>
            </button>
            <button @click="lastMove" class="control-btn" :disabled="currentMoveIndex >= evaluations.length - 1"
                title="End">
                <span>⏭</span>
            </button>
        </div>

        <!-- Loading Overlay -->
        <div v-if="isAnalyzing" class="loading-overlay">
            <div class="loading-card">
                <div class="spinner"></div>
                <p class="loading-text">Analyzing with Stockfish</p>
                <p class="loading-progress">{{ analyzedMoves }}/{{ totalMoves }} moves</p>
            </div>
        </div>
    </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Chess } from 'chess.js'

interface GameData {
    end_time?: number
    white?: { username?: string; rating?: number; result?: string }
    black?: { username?: string; rating?: number; result?: string }
    time_class?: string
    eco?: string
    pgn?: string
}

interface TopMove {
    move: string
    san: string
    eval: number
    is_mate: boolean
}

interface Evaluation {
    move_number: number
    move: string
    move_san: string
    fen: string
    evaluation: any
    centipawns: number
    centipawns_before: number
    centipawns_change: number
    quality: string
    is_white: boolean
    top_moves: TopMove[]
    was_best: boolean
}

const router = useRouter()
const route = useRoute()

const gameData = ref<GameData | null>(null)
const evaluations = ref<Evaluation[]>([])
const currentMoveIndex = ref(-1)
const board = ref<Chess>(new Chess())
const isAnalyzing = ref(false)
const analyzedMoves = ref(0)
const totalMoves = ref(0)
const lastFromSquare = ref<string | null>(null)
const lastToSquare = ref<string | null>(null)

const getToken = () => localStorage.getItem('session_token')

onMounted(async () => {
    const gameParam = route.query.game
    if (gameParam) {
        try {
            gameData.value = JSON.parse(gameParam as string)
            await analyzeGame()
        } catch (e) {
            console.error('Error parsing game data:', e)
        }
    }
})

const analyzeGame = async () => {
    if (!gameData.value?.pgn) return

    isAnalyzing.value = true
    analyzedMoves.value = 0
    totalMoves.value = gameData.value.pgn.split(/\d+\./).length - 1

    try {
        const response = await fetch('http://localhost:8000/api/analysis/analyze-game', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_token: getToken(),
                pgn: gameData.value.pgn
            })
        })

        const data = await response.json()
        if (data.moves) {
            evaluations.value = data.moves
            await nextTick()
        }
    } catch (e) {
        console.error('Error analyzing game:', e)
    } finally {
        isAnalyzing.value = false
    }
}

const boardSquares = computed(() => {
    const squares: any[] = []
    const fen = board.value.fen()
    const boardPart = fen.split(' ')[0]
    const rows = boardPart.split('/')

    for (let i = 0; i < 8; i++) {
        const row = rows[i]
        for (let j = 0; j < row.length; j++) {
            const char = row[j]
            if (char === char.toUpperCase() && char !== char.toLowerCase()) {
                squares.push(char)
            } else if (!isNaN(Number(char))) {
                for (let k = 0; k < Number(char); k++) {
                    squares.push(null)
                }
            } else {
                squares.push(char)
            }
        }
    }
    return squares
})

const currentEvaluation = computed(() => {
    if (currentMoveIndex.value >= 0 && currentMoveIndex.value < evaluations.value.length) {
        return evaluations.value[currentMoveIndex.value]
    }
    return null
})

const currentMoveQuality = computed(() => {
    return currentEvaluation.value?.quality || null
})

const evalBarWidth = computed(() => {
    if (!currentEvaluation.value?.centipawns && currentEvaluation.value?.centipawns !== 0) return 50
    const cp = currentEvaluation.value.centipawns
    return Math.max(0, Math.min(100, 50 + cp / 40))
})

const squareColor = (index: number) => {
    const row = Math.floor(index / 8)
    const col = index % 8
    return (row + col) % 2 === 0 ? 'light' : 'dark'
}

const isHighlightedSquare = (index: number) => {
    const row = Math.floor(index / 8)
    const col = index % 8
    const square = String.fromCharCode(97 + col) + (8 - row)
    return square === lastFromSquare.value || square === lastToSquare.value
}

const getPieceSymbol = (piece: string) => {
    const symbols: Record<string, string> = {
        'P': '♙', 'p': '♟', 'N': '♘', 'n': '♞', 'B': '♗', 'b': '♝',
        'R': '♖', 'r': '♜', 'Q': '♕', 'q': '♛', 'K': '♔', 'k': '♚'
    }
    return symbols[piece] || ''
}

const formatEval = (cp: number) => {
    if (!cp && cp !== 0) return '—'
    return (cp / 100).toFixed(2)
}

const formatDate = (timestamp?: number) => {
    if (!timestamp) return ''
    return new Date(timestamp * 1000).toLocaleDateString()
}

const getResultClass = () => {
    if (gameData.value?.white?.result === 'win') return 'white-win'
    if (gameData.value?.black?.result === 'win') return 'black-win'
    return 'draw'
}

const getPlayerResult = (result?: string) => {
    if (result === 'win') return '✓ Win'
    if (result === 'draw') return '= Draw'
    return '✗ Loss'
}

const getQualityIcon = (quality: string) => {
    const icons: Record<string, string> = {
        'blunder': '❌',
        'mistake': '⚠️',
        'inaccuracy': '⚡',
        'good': '✓',
        'excellent': '✨'
    }
    return icons[quality] || '•'
}

const goToMove = (index: number) => {
    board.value = new Chess()
    for (let i = 0; i <= index && i < evaluations.value.length; i++) {
        const move = board.value.move(evaluations.value[i].move)
        if (move) {
            lastFromSquare.value = move.from
            lastToSquare.value = move.to
        }
    }
    currentMoveIndex.value = index
}

const nextMove = () => {
    if (currentMoveIndex.value < evaluations.value.length - 1) {
        goToMove(currentMoveIndex.value + 1)
    }
}

const previousMove = () => {
    if (currentMoveIndex.value > 0) {
        goToMove(currentMoveIndex.value - 1)
    } else if (currentMoveIndex.value >= 0) {
        board.value = new Chess()
        currentMoveIndex.value = -1
        lastFromSquare.value = null
        lastToSquare.value = null
    }
}

const firstMove = () => {
    board.value = new Chess()
    currentMoveIndex.value = -1
    lastFromSquare.value = null
    lastToSquare.value = null
}

const lastMove = () => {
    if (evaluations.value.length > 0) {
        goToMove(evaluations.value.length - 1)
    }
}
</script>

<style scoped>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

.analysis-app {
    display: flex;
    flex-direction: column;
    height: 100vh;
    background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    overflow: hidden;
}

/* Top Navigation */
.top-nav {
    background: white;
    border-bottom: 1px solid #e2e8f0;
    padding: 16px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    z-index: 100;
}

.nav-left,
.nav-right {
    flex: 1;
}

.back-link {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    color: #667eea;
    text-decoration: none;
    font-weight: 600;
    transition: color 0.3s;
}

.back-link:hover {
    color: #764ba2;
}

.back-link .icon {
    font-size: 18px;
}

.nav-center {
    flex: 1;
    text-align: center;
}

.nav-title {
    font-size: 24px;
    font-weight: 700;
    color: #1a202c;
}

.nav-right {
    text-align: right;
}

.game-title {
    font-size: 14px;
    color: #718096;
}

.player {
    font-weight: 600;
    color: #2d3748;
}

.vs {
    margin: 0 8px;
    color: #a0aec0;
}

/* Main Layout */
.analysis-main {
    display: grid;
    grid-template-columns: 380px 1fr 320px;
    gap: 20px;
    padding: 20px;
    flex: 1;
    overflow: hidden;
}

.sidebar-left,
.sidebar-right,
.main-content {
    display: flex;
    flex-direction: column;
    gap: 20px;
    overflow-y: auto;
    padding-right: 8px;
}

.sidebar-left::-webkit-scrollbar,
.sidebar-right::-webkit-scrollbar,
.main-content::-webkit-scrollbar {
    width: 6px;
}

.sidebar-left::-webkit-scrollbar-track,
.sidebar-right::-webkit-scrollbar-track,
.main-content::-webkit-scrollbar-track {
    background: transparent;
}

.sidebar-left::-webkit-scrollbar-thumb,
.sidebar-right::-webkit-scrollbar-thumb,
.main-content::-webkit-scrollbar-thumb {
    background: #cbd5e0;
    border-radius: 3px;
}

/* Card Component */
.card {
    background: white;
    border-radius: 12px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    overflow: hidden;
    transition: box-shadow 0.3s;
}

.card:hover {
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
}

.card-header {
    padding: 16px;
    border-bottom: 1px solid #e2e8f0;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.card-header h3 {
    font-size: 16px;
    font-weight: 700;
    color: #1a202c;
}

.card-header.sticky {
    position: sticky;
    top: 0;
    background: white;
    z-index: 10;
}

/* Game Header Card */
.game-header-card {
    padding: 20px;
}

.game-result {
    text-align: center;
    margin-bottom: 20px;
}

.result-badge {
    display: inline-block;
    padding: 12px 24px;
    border-radius: 8px;
    font-size: 20px;
    font-weight: 700;
    color: white;
}

.result-badge.white-win {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.result-badge.black-win {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.result-badge.draw {
    background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
}

.players-grid {
    display: grid;
    gap: 12px;
    margin-bottom: 16px;
}

.player-card {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px;
    background: #f7fafc;
    border-radius: 8px;
    border-left: 3px solid #667eea;
}

.player-card.black {
    border-left-color: #1a202c;
}

.player-avatar {
    font-size: 24px;
}

.player-info {
    flex: 1;
}

.player-name {
    font-weight: 600;
    color: #1a202c;
    font-size: 13px;
}

.player-rating {
    font-size: 12px;
    color: #718096;
}

.player-result-text {
    font-size: 12px;
    font-weight: 600;
    padding: 4px 8px;
    border-radius: 4px;
}

.player-result-text.win {
    background: #d1fae5;
    color: #065f46;
}

.player-result-text.draw {
    background: #fef3c7;
    color: #92400e;
}

.player-result-text.resigned,
.player-result-text.checkmated,
.player-result-text.timeout {
    background: #fee2e2;
    color: #7f1d1d;
}

.game-meta {
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding-top: 12px;
    border-top: 1px solid #e2e8f0;
}

.meta-item {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    color: #718096;
}

.meta-icon {
    font-size: 14px;
}

/* Board Card */
.board-card {
    padding: 16px;
    display: flex;
    flex-direction: column;
}

.board-wrapper {
    display: flex;
    justify-content: center;
    margin-bottom: 12px;
}

.chess-board {
    display: grid;
    grid-template-columns: repeat(8, 1fr);
    gap: 0;
    width: 100%;
    aspect-ratio: 1;
    border: 3px solid #2d3748;
    background: #8b7355;
    position: relative;
    border-radius: 4px;
    overflow: hidden;
}

.square {
    display: flex;
    justify-content: center;
    align-items: center;
    font-size: 24px;
    line-height: 1;
    aspect-ratio: 1;
}

.square.light {
    background: #f0d9b5;
}

.square.dark {
    background: #b58863;
}

.square.highlighted {
    background: #baca44;
    box-shadow: inset 0 0 0 2px #86a23e;
}

.piece {
    user-select: none;
    text-shadow: 0 1px 1px rgba(0, 0, 0, 0.2);
}

.piece.white-piece {
    color: #ffffff;
    text-shadow: 0 2px 3px rgba(0, 0, 0, 0.4);
}

.piece.black-piece {
    color: #000000;
}

.quality-display {
    text-align: center;
}

.quality-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.quality-badge.blunder {
    background: #fee2e2;
    color: #991b1b;
}

.quality-badge.mistake {
    background: #fed7aa;
    color: #92400e;
}

.quality-badge.inaccuracy {
    background: #fef3c7;
    color: #78350f;
}

.quality-badge.excellent {
    background: #dcfce7;
    color: #166534;
}

.quality-badge.good {
    background: #dbeafe;
    color: #1e40af;
}

/* Analysis Card */
.analysis-card {
    padding: 20px;
}

.analysis-content {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.eval-section {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.eval-label {
    font-size: 12px;
    font-weight: 600;
    color: #718096;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.eval-bar-container {
    display: flex;
    gap: 12px;
    align-items: center;
}

.eval-bar {
    flex: 1;
    height: 24px;
    background: #e2e8f0;
    border-radius: 6px;
    overflow: hidden;
}

.eval-white {
    height: 100%;
    background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    transition: width 0.3s ease;
}

.eval-value {
    min-width: 50px;
    text-align: right;
    font-weight: 700;
    font-size: 16px;
    color: #1a202c;
}

/* Metrics Grid */
.metrics-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
}

.metric-box {
    padding: 14px;
    background: #f7fafc;
    border-radius: 8px;
    border: 1px solid #e2e8f0;
}

.metric-label {
    font-size: 11px;
    font-weight: 600;
    color: #718096;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 6px;
}

.metric-value {
    font-size: 16px;
    font-weight: 700;
    color: #1a202c;
    display: flex;
    align-items: center;
    gap: 6px;
}

.metric-value.positive {
    color: #059669;
}

.metric-value.negative {
    color: #dc2626;
}

.quality-icon {
    font-size: 18px;
    margin-right: 4px;
}

.badge-yes {
    background: #dcfce7;
    color: #166534;
    padding: 4px 8px;
    border-radius: 4px;
    font-size: 12px;
    font-weight: 700;
}

.badge-no {
    background: #fee2e2;
    color: #991b1b;
    padding: 4px 8px;
    border-radius: 4px;
    font-size: 12px;
    font-weight: 700;
}

/* Alternatives Section */
.alternatives-section {
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid #e2e8f0;
}

.alternatives-header {
    margin-bottom: 12px;
}

.alternatives-header h4 {
    font-size: 13px;
    font-weight: 700;
    color: #1a202c;
}

.alternatives-list {
    display: grid;
    gap: 8px;
}

.alternative-item {
    display: grid;
    grid-template-columns: 40px 60px 1fr;
    gap: 12px;
    align-items: center;
    padding: 10px 12px;
    background: #f7fafc;
    border-radius: 6px;
    border: 1px solid #e2e8f0;
    transition: all 0.2s;
}

.alternative-item:hover {
    background: #edf2f7;
    border-color: #cbd5e0;
}

.alternative-item.is-played {
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
    border-color: #667eea;
    font-weight: 600;
}

.alt-rank {
    font-weight: 700;
    color: #667eea;
    text-align: center;
    font-size: 12px;
}

.alt-move {
    font-weight: 600;
    color: #1a202c;
}

.alt-eval {
    text-align: right;
    font-weight: 700;
    color: #667eea;
}

.alt-eval.is-mate {
    color: #dc2626;
}

/* History Card */
.history-card {
    padding: 20px;
}

.history-list {
    display: grid;
    gap: 8px;
}

.history-item {
    display: grid;
    grid-template-columns: 60px 80px 1fr;
    gap: 12px;
    align-items: center;
    padding: 10px 12px;
    background: #f7fafc;
    border-radius: 8px;
    border-left: 3px solid transparent;
    transition: all 0.2s;
}

.history-item:hover {
    background: #edf2f7;
}

.history-item.active {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.history-item.quality-blunder {
    border-left-color: #dc2626;
}

.history-item.quality-mistake {
    border-left-color: #f97316;
}

.history-item.quality-inaccuracy {
    border-left-color: #f59e0b;
}

.history-item.quality-excellent {
    border-left-color: #059669;
}

.history-item.quality-good {
    border-left-color: #3b82f6;
}

.hist-move {
    font-weight: 600;
    font-size: 14px;
}

.hist-eval {
    text-align: center;
    font-weight: 700;
    font-size: 14px;
    color: #667eea;
}

.history-item.active .hist-eval {
    color: white;
}

.hist-badge {
    text-align: right;
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    padding: 2px 6px;
    border-radius: 3px;
}

.hist-badge.blunder {
    background: rgba(220, 38, 38, 0.2);
    color: #991b1b;
}

.hist-badge.mistake {
    background: rgba(249, 115, 22, 0.2);
    color: #92400e;
}

.hist-badge.inaccuracy {
    background: rgba(245, 158, 11, 0.2);
    color: #78350f;
}

.hist-badge.excellent {
    background: rgba(5, 150, 105, 0.2);
    color: #065f46;
}

.hist-badge.good {
    background: rgba(59, 130, 246, 0.2);
    color: #1e40af;
}

.history-item.active .hist-badge {
    background: rgba(255, 255, 255, 0.2);
    color: white;
}

/* Moves Card */
.moves-card {
    display: flex;
    flex-direction: column;
    max-height: 100%;
}

.move-count {
    font-size: 12px;
    background: #667eea;
    color: white;
    padding: 2px 8px;
    border-radius: 4px;
    min-width: 24px;
    text-align: center;
}

.moves-container {
    display: flex;
    flex-direction: column;
    gap: 4px;
    overflow-y: auto;
    padding: 8px;
    flex: 1;
}

.move-item {
    display: grid;
    grid-template-columns: 30px 1fr 24px;
    gap: 8px;
    align-items: center;
    padding: 10px 12px;
    background: #f7fafc;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s;
    border-left: 3px solid transparent;
}

.move-item:hover {
    background: #e2e8f0;
}

.move-item.active {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.move-item.quality-blunder {
    border-left-color: #dc2626;
}

.move-item.quality-mistake {
    border-left-color: #f97316;
}

.move-item.quality-inaccuracy {
    border-left-color: #f59e0b;
}

.move-item.quality-excellent {
    border-left-color: #059669;
}

.move-item.quality-good {
    border-left-color: #3b82f6;
}

.move-number {
    font-weight: 700;
    color: #667eea;
}

.move-item.active .move-number {
    color: white;
}

.move-info {
    display: flex;
    flex-direction: column;
    gap: 2px;
}

.move-san {
    font-weight: 600;
    font-size: 13px;
}

.move-eval {
    font-size: 11px;
    color: #718096;
    opacity: 0.8;
}

.move-item.active .move-eval {
    color: rgba(255, 255, 255, 0.8);
}

/* Bottom Controls */
.bottom-controls {
    background: white;
    border-top: 1px solid #e2e8f0;
    padding: 16px 24px;
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 16px;
    box-shadow: 0 -2px 8px rgba(0, 0, 0, 0.05);
}

.control-btn {
    width: 44px;
    height: 44px;
    border-radius: 8px;
    border: none;
    background: #667eea;
    color: white;
    font-size: 18px;
    cursor: pointer;
    transition: all 0.3s;
    font-weight: 600;
    display: flex;
    align-items: center;
    justify-content: center;
}

.control-btn:hover:not(:disabled) {
    background: #764ba2;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.control-btn:disabled {
    background: #cbd5e0;
    cursor: not-allowed;
    color: #a0aec0;
}

.move-counter {
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 700;
    color: #1a202c;
    min-width: 80px;
    justify-content: center;
    background: #f7fafc;
    padding: 8px 16px;
    border-radius: 8px;
}

.current {
    font-size: 18px;
    color: #667eea;
}

.separator {
    color: #cbd5e0;
}

.total {
    font-size: 16px;
    color: #718096;
}

/* Loading Overlay */
.loading-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.6);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 9999;
    backdrop-filter: blur(4px);
}

.loading-card {
    background: white;
    padding: 40px;
    border-radius: 16px;
    text-align: center;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.spinner {
    width: 50px;
    height: 50px;
    border: 4px solid #e2e8f0;
    border-top-color: #667eea;
    border-radius: 50%;
    animation: spin 1s linear infinite;
    margin: 0 auto 20px;
}

@keyframes spin {
    0% {
        transform: rotate(0deg);
    }

    100% {
        transform: rotate(360deg);
    }
}

.loading-text {
    font-size: 18px;
    font-weight: 700;
    color: #1a202c;
    margin-bottom: 8px;
}

.loading-progress {
    font-size: 14px;
    color: #718096;
}

/* Responsive */
@media (max-width: 1400px) {
    .analysis-main {
        grid-template-columns: 1fr;
    }

    .sidebar-left,
    .sidebar-right {
        display: none;
    }

    .main-content {
        max-height: none;
    }
}

@media (max-width: 768px) {
    .analysis-main {
        padding: 12px;
        gap: 12px;
    }

    .top-nav {
        padding: 12px;
        flex-direction: column;
        gap: 12px;
    }

    .nav-title {
        font-size: 18px;
    }

    .metrics-grid {
        grid-template-columns: 1fr;
    }

    .control-btn {
        width: 40px;
        height: 40px;
        font-size: 16px;
    }
}
</style>
