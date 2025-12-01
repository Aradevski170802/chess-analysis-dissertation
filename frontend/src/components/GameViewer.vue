<template>
    <teleport to="body">
        <div v-if="isVisible" class="modal-overlay" @click="handleClose">
            <div class="modal-content" @click.stop>
                <!-- Header -->
                <div class="game-header">
                    <h2>Game Viewer</h2>
                    <button class="close-btn" @click="handleClose">✕</button>
                </div>

                <!-- Game Info -->
                <div class="game-info">
                    <div class="player-info">
                        <span :class="{ winner: gameData?.white?.result === 'win' }">
                            ♔ {{ gameData?.white?.username }} ({{ gameData?.white?.rating }})
                        </span>
                        <span class="vs">vs</span>
                        <span :class="{ winner: gameData?.black?.result === 'win' }">
                            ♚ {{ gameData?.black?.username }} ({{ gameData?.black?.rating }})
                        </span>
                    </div>
                    <div class="game-details">
                        <span>📊 {{ gameData?.time_class }}</span>
                        <span v-if="gameData?.eco">📖 {{ gameData.eco }}</span>
                        <span>📅 {{ formatDate(gameData?.end_time) }}</span>
                    </div>
                    <div class="result">
                        <strong>Result: {{ getResultText() }}</strong>
                    </div>
                </div>

                <!-- Chess Board Container -->
                <div class="board-container">
                    <!-- Board -->
                    <div class="chess-board">
                        <div v-for="(piece, index) in boardSquares" :key="index" class="square"
                            :class="[squareColor(index), { highlighted: isHighlightedSquare(index) }]">
                            <div v-if="piece" class="piece"
                                :class="piece === piece.toUpperCase() ? 'white-piece' : 'black-piece'">
                                {{ getPieceSymbol(piece) }}
                            </div>
                        </div>
                    </div>

                    <!-- Move List -->
                    <div class="moves-panel">
                        <h3>Moves ({{ moves.length }})</h3>
                        <div class="moves-list">
                            <div v-for="(move, index) in moves" :key="index" class="move-item"
                                :class="{ active: currentMoveIndex === index }" @click="goToMove(index)">
                                <span class="move-number">{{ Math.floor(index / 2) + 1 }}.</span>
                                <span class="move-text">{{ move }}</span>
                            </div>
                        </div>

                        <!-- Evaluation Panel -->
                        <div class="evaluation-panel" v-if="evaluations.length > 0">
                            <h3>📊 Evaluation</h3>
                            <div v-if="currentEvaluation" class="eval-display">
                                <div class="eval-bar">
                                    <div class="eval-white" :style="{ width: evalBarWidth + '%' }"></div>
                                </div>
                                <div class="eval-text">
                                    <span v-if="currentEvaluation.centipawns !== null">
                                        {{ formatEvaluation(currentEvaluation.centipawns) }}
                                    </span>
                                    <span v-else-if="currentEvaluation.evaluation?.type === 'mate'">
                                        M{{ currentEvaluation.evaluation.value }}
                                    </span>
                                </div>
                            </div>
                            <div v-else class="eval-display">
                                <span class="loading-text">Analyzing...</span>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Controls -->
                <div class="controls">
                    <button @click="previousMove" :disabled="currentMoveIndex < 0">⬅ Previous</button>
                    <button @click="firstMove" :disabled="currentMoveIndex < 0">⏮ Start</button>
                    <span class="move-counter">Move {{ currentMoveIndex + 1 }} / {{ moves.length }}</span>
                    <button @click="nextMove" :disabled="currentMoveIndex >= moves.length - 1">Next ➜</button>
                    <button @click="lastMove" :disabled="currentMoveIndex >= moves.length - 1">End ⏭</button>
                </div>

                <!-- Analysis Status -->
                <div v-if="isAnalyzing" class="analysis-status">
                    <span>🔄 Analyzing game with Stockfish...</span>
                </div>
            </div>
        </div>
    </teleport>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { Chess } from 'chess.js'

interface GameData {
    end_time?: number
    white?: {
        username?: string
        rating?: number
        result?: string
    }
    black?: {
        username?: string
        rating?: number
        result?: string
    }
    time_class?: string
    eco?: string
    pgn?: string
}

interface EvaluationData {
    move_number: number
    move: string
    move_san: string
    fen: string
    evaluation: any
    best_move: string
    centipawns: number | null
}

const props = defineProps<{
    game: GameData | null
    visible: boolean
}>()

const emit = defineEmits(['close'])

const gameData = ref<GameData | null>(null)
const isVisible = ref(false)
const isAnalyzing = ref(false)
const currentMoveIndex = ref(-1)
const board = ref<Chess>(new Chess())
const moves = ref<string[]>([])
const evaluations = ref<EvaluationData[]>([])
const lastFromSquare = ref<string | null>(null)
const lastToSquare = ref<string | null>(null)

// Get token for API calls
const getToken = () => localStorage.getItem('session_token')

// Update visibility and game data
if (props.visible && props.game) {
    console.log('GameViewer: Opening with game:', props.game)
    gameData.value = props.game
    isVisible.value = true
    initializeBoard()
} else {
    isVisible.value = props.visible
}

// Watch props changes
watch(() => props.visible, (newVisible) => {
    console.log('GameViewer: visible changed to', newVisible)
    if (newVisible && props.game) {
        gameData.value = props.game
        initializeBoard()
    }
    isVisible.value = newVisible
})

watch(() => props.game, (newGame) => {
    console.log('GameViewer: game changed to', newGame)
    if (newGame && props.visible) {
        gameData.value = newGame
        isVisible.value = true
        initializeBoard()
    }
})

// Initialize board with PGN
function initializeBoard() {
    try {
        console.log('Initializing board...')
        board.value = new Chess()
        moves.value = []
        evaluations.value = []
        currentMoveIndex.value = -1
        lastFromSquare.value = null
        lastToSquare.value = null

        if (gameData.value?.pgn) {
            const pgnText = gameData.value.pgn
            const lines = pgnText.split('\n')
            const movesLine = lines.find(line => line.trim() && !line.startsWith('['))

            if (movesLine) {
                const moveTokens = movesLine.trim().split(/\s+/)

                for (const token of moveTokens) {
                    if (token.match(/^\d+\./) || token === '*' || token === '1/2-1/2' || token === '') {
                        continue
                    }

                    try {
                        const move = board.value.move(token)
                        if (move) {
                            moves.value.push(token)
                        }
                    } catch (e) {
                        // Skip invalid moves
                    }
                }
            }
        }

        board.value = new Chess()
        console.log('Board initialized with', moves.value.length, 'moves')

        // Start analysis
        analyzeGame()
    } catch (e) {
        console.error('Error initializing board:', e)
    }
}

// Analyze game with Stockfish
async function analyzeGame() {
    if (!gameData.value?.pgn) return

    try {
        isAnalyzing.value = true
        console.log('Analyzing game with Stockfish...')

        const response = await fetch('http://localhost:8000/api/analysis/analyze-game', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                session_token: getToken(),
                pgn: gameData.value.pgn
            })
        })

        const data = await response.json()
        if (data.moves) {
            evaluations.value = data.moves
            console.log('Game analyzed! Moves:', data.total_moves)
        }
    } catch (e) {
        console.error('Error analyzing game:', e)
    } finally {
        isAnalyzing.value = false
    }
}

// Get current board state
const boardSquares = computed(() => {
    try {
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
    } catch (e) {
        return Array(64).fill(null)
    }
})

// Get current evaluation
const currentEvaluation = computed(() => {
    if (currentMoveIndex.value >= 0 && currentMoveIndex.value < evaluations.value.length) {
        return evaluations.value[currentMoveIndex.value]
    }
    return null
})

// Get evaluation bar width (50 = equal, 0 = black winning, 100 = white winning)
const evalBarWidth = computed(() => {
    if (!currentEvaluation.value?.centipawns && currentEvaluation.value?.centipawns !== 0) return 50
    const cp = currentEvaluation.value.centipawns
    // Convert centipawns to percentage (clamped 0-100)
    // Centipawns: -2000 to 2000 maps to 0-100
    return Math.max(0, Math.min(100, 50 + cp / 40))
})

// Get square color
function squareColor(index: number) {
    const row = Math.floor(index / 8)
    const col = index % 8
    return (row + col) % 2 === 0 ? 'light' : 'dark'
}

// Check if square is highlighted
function isHighlightedSquare(index: number) {
    const row = Math.floor(index / 8)
    const col = index % 8
    const square = String.fromCharCode(97 + col) + (8 - row)
    return square === lastFromSquare.value || square === lastToSquare.value
}

// Get piece symbol
function getPieceSymbol(piece: string) {
    const symbols: Record<string, string> = {
        'P': '♙', 'p': '♟',
        'N': '♘', 'n': '♞',
        'B': '♗', 'b': '♝',
        'R': '♖', 'r': '♜',
        'Q': '♕', 'q': '♛',
        'K': '♔', 'k': '♚'
    }
    return symbols[piece] || ''
}

// Format evaluation
function formatEvaluation(centipawns: number) {
    return (centipawns / 100).toFixed(2)
}

// Navigate moves
function goToMove(index: number) {
    try {
        board.value = new Chess()

        for (let i = 0; i <= index && i < moves.value.length; i++) {
            const move = board.value.move(moves.value[i])
            if (move) {
                lastFromSquare.value = move.from
                lastToSquare.value = move.to
            }
        }

        currentMoveIndex.value = index
    } catch (e) {
        console.error('Error navigating to move:', e)
    }
}

function nextMove() {
    if (currentMoveIndex.value < moves.value.length - 1) {
        goToMove(currentMoveIndex.value + 1)
    }
}

function previousMove() {
    if (currentMoveIndex.value > 0) {
        goToMove(currentMoveIndex.value - 1)
    } else if (currentMoveIndex.value >= 0) {
        board.value = new Chess()
        currentMoveIndex.value = -1
        lastFromSquare.value = null
        lastToSquare.value = null
    }
}

function firstMove() {
    board.value = new Chess()
    currentMoveIndex.value = -1
    lastFromSquare.value = null
    lastToSquare.value = null
}

function lastMove() {
    if (moves.value.length > 0) {
        goToMove(moves.value.length - 1)
    }
}

function handleClose() {
    console.log('Closing GameViewer')
    isVisible.value = false
    emit('close')
}

function getResultText() {
    if (!gameData.value) return ''
    if (gameData.value.white?.result === 'win') return '1-0 (White wins)'
    if (gameData.value.black?.result === 'win') return '0-1 (Black wins)'
    return '½-½ (Draw)'
}

function formatDate(timestamp?: number) {
    if (!timestamp) return ''
    return new Date(timestamp * 1000).toLocaleString()
}
</script>

<style scoped>
.modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.7);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 9999;
}

.modal-content {
    background: white;
    border-radius: 12px;
    padding: 20px;
    max-width: 900px;
    width: 95%;
    max-height: 95vh;
    overflow-y: auto;
    box-shadow: 0 10px 50px rgba(0, 0, 0, 0.3);
}

.game-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
    border-bottom: 2px solid #667eea;
    padding-bottom: 15px;
}

.game-header h2 {
    margin: 0;
    color: #333;
}

.close-btn {
    background: #ff6b6b;
    color: white;
    border: none;
    border-radius: 50%;
    width: 40px;
    height: 40px;
    font-size: 24px;
    cursor: pointer;
    transition: background 0.3s;
}

.close-btn:hover {
    background: #ff5252;
}

.game-info {
    background: #f5f5f5;
    padding: 15px;
    border-radius: 8px;
    margin-bottom: 20px;
}

.player-info {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 600;
    font-size: 16px;
    margin-bottom: 10px;
    flex-wrap: wrap;
    gap: 10px;
}

.player-info .winner {
    color: #2e7d32;
}

.vs {
    color: #999;
}

.game-details {
    display: flex;
    gap: 20px;
    font-size: 14px;
    color: #666;
    margin-bottom: 10px;
    flex-wrap: wrap;
}

.result {
    color: #667eea;
    font-size: 14px;
}

.board-container {
    display: flex;
    gap: 20px;
    margin-bottom: 20px;
}

.chess-board {
    display: grid;
    grid-template-columns: repeat(8, 1fr);
    gap: 0;
    width: 400px;
    height: 400px;
    border: 3px solid #333;
    background: #8b7355;
}

.square {
    width: 50px;
    height: 50px;
    display: flex;
    justify-content: center;
    align-items: center;
    position: relative;
    font-size: 32px;
    line-height: 1;
}

.square.light {
    background: #f0d9b5;
}

.square.dark {
    background: #b58863;
}

.square.highlighted {
    background: #baca44;
}

.piece {
    user-select: none;
}

.piece.white-piece {
    color: #fff;
    text-shadow: 1px 1px 2px #000;
}

.piece.black-piece {
    color: #000;
}

.moves-panel {
    flex: 1;
    background: #f9f9f9;
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 15px;
    max-height: 400px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
}

.moves-panel h3 {
    margin: 0 0 10px 0;
    color: #333;
}

.moves-list {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
    flex: 1;
    overflow-y: auto;
    margin-bottom: 10px;
}

.move-item {
    padding: 8px 12px;
    background: white;
    border: 1px solid #ddd;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
    font-size: 14px;
}

.move-item:hover {
    background: #e3f2fd;
    border-color: #667eea;
}

.move-item.active {
    background: #667eea;
    color: white;
    border-color: #667eea;
    font-weight: bold;
}

.move-number {
    font-weight: bold;
    color: #667eea;
}

.move-item.active .move-number {
    color: white;
}

.evaluation-panel {
    margin-top: auto;
    padding: 10px;
    background: #e8f4f8;
    border-radius: 6px;
    border-top: 2px solid #667eea;
}

.evaluation-panel h3 {
    margin: 0 0 8px 0;
    font-size: 13px;
    color: #333;
}

.eval-display {
    display: flex;
    align-items: center;
    gap: 10px;
}

.eval-bar {
    flex: 1;
    height: 20px;
    background: #ccc;
    border-radius: 4px;
    overflow: hidden;
    border: 1px solid #999;
}

.eval-white {
    height: 100%;
    background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    transition: width 0.3s;
}

.eval-text {
    min-width: 50px;
    text-align: center;
    font-weight: bold;
    color: #333;
    font-size: 12px;
}

.loading-text {
    color: #667eea;
    font-size: 12px;
}

.controls {
    display: flex;
    gap: 10px;
    justify-content: center;
    align-items: center;
    flex-wrap: wrap;
    padding: 15px;
    background: #f5f5f5;
    border-radius: 8px;
}

.controls button {
    padding: 10px 20px;
    background: #667eea;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-weight: 600;
    transition: background 0.3s;
}

.controls button:hover:not(:disabled) {
    background: #764ba2;
}

.controls button:disabled {
    background: #ccc;
    cursor: not-allowed;
}

.move-counter {
    font-weight: 600;
    color: #667eea;
    min-width: 120px;
    text-align: center;
}

.analysis-status {
    text-align: center;
    padding: 10px;
    background: #fff3cd;
    border: 1px solid #ffc107;
    border-radius: 6px;
    color: #856404;
    font-size: 14px;
}

@media (max-width: 768px) {
    .board-container {
        flex-direction: column;
    }

    .chess-board {
        width: 100%;
        height: 400px;
    }

    .moves-panel {
        max-height: 300px;
    }
}
</style>
