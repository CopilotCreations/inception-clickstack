/**
 * Recursive Web - Main JavaScript
 * Handles recursive frame generation, navigation, and interactive elements
 */

class RecursiveWeb {
    constructor(config = {}) {
        this.currentDepth = config.initialDepth || 0;
        this.maxDepth = config.maxDepth || 10;
        this.history = [];
        this.levelData = new Map();
        this.puzzleStates = new Map();
        
        // Performance settings
        this.maxRenderedFrames = config.maxRenderedFrames || 5;
        this.scaleRatio = config.scaleRatio || 0.8;
        
        // DOM Elements
        this.elements = {
            currentDepth: document.getElementById('current-depth'),
            maxDepthDisplay: document.getElementById('max-depth'),
            maxDepthInput: document.getElementById('max-depth-input'),
            levelContent: document.getElementById('level-content'),
            puzzleArea: document.getElementById('puzzle-area'),
            recursiveFrame: document.getElementById('recursive-frame'),
            btnBack: document.getElementById('btn-back'),
            btnReset: document.getElementById('btn-reset'),
            recursiveContainer: document.getElementById('recursive-container')
        };
        
        this.init();
    }
    
    /**
     * Initialize the application
     */
    init() {
        this.bindEvents();
        this.loadLevel(this.currentDepth);
        this.renderRecursiveFrames();
        this.updateUI();
    }
    
    /**
     * Bind event listeners
     */
    bindEvents() {
        // Frame click to dive deeper
        if (this.elements.recursiveFrame) {
            this.elements.recursiveFrame.addEventListener('click', () => this.diveDeeper());
            this.elements.recursiveFrame.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    this.diveDeeper();
                }
            });
        }
        
        // Navigation buttons
        if (this.elements.btnBack) {
            this.elements.btnBack.addEventListener('click', () => this.goBack());
        }
        
        if (this.elements.btnReset) {
            this.elements.btnReset.addEventListener('click', () => this.reset());
        }
        
        // Max depth input
        if (this.elements.maxDepthInput) {
            this.elements.maxDepthInput.addEventListener('change', (e) => {
                const newMax = parseInt(e.target.value, 10);
                if (newMax >= 1 && newMax <= 20) {
                    this.maxDepth = newMax;
                    this.updateUI();
                    this.renderRecursiveFrames();
                }
            });
        }
        
        // Keyboard navigation
        document.addEventListener('keydown', (e) => {
            if (e.key === 'ArrowDown' || e.key === 'ArrowRight') {
                e.preventDefault();
                this.diveDeeper();
            } else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') {
                e.preventDefault();
                this.goBack();
            } else if (e.key === 'Escape') {
                this.reset();
            }
        });
    }
    
    /**
     * Navigate deeper into the recursion
     */
    diveDeeper() {
        if (this.currentDepth >= this.maxDepth) {
            this.showNotification('Maximum depth reached!');
            return;
        }
        
        this.history.push(this.currentDepth);
        this.currentDepth++;
        
        this.loadLevel(this.currentDepth);
        this.renderRecursiveFrames();
        this.updateUI();
        this.animateTransition();
    }
    
    /**
     * Navigate back to previous level
     */
    goBack() {
        if (this.history.length === 0) {
            return;
        }
        
        this.currentDepth = this.history.pop();
        this.loadLevel(this.currentDepth);
        this.renderRecursiveFrames();
        this.updateUI();
    }
    
    /**
     * Reset to the initial state
     */
    reset() {
        this.currentDepth = 0;
        this.history = [];
        this.puzzleStates.clear();
        
        this.loadLevel(this.currentDepth);
        this.renderRecursiveFrames();
        this.updateUI();
    }
    
    /**
     * Load content for a specific level
     * @param {number} depth - The depth level to load
     */
    async loadLevel(depth) {
        if (this.levelData.has(depth)) {
            this.displayLevelContent(this.levelData.get(depth));
            return;
        }
        
        try {
            const response = await fetch(`/api/level/${depth}`);
            if (response.ok) {
                const data = await response.json();
                this.levelData.set(depth, data);
                this.displayLevelContent(data);
            } else {
                // Fallback to generated content
                const generatedData = this.generateLevelContent(depth);
                this.levelData.set(depth, generatedData);
                this.displayLevelContent(generatedData);
            }
        } catch (error) {
            // Fallback for offline or error states
            const generatedData = this.generateLevelContent(depth);
            this.levelData.set(depth, generatedData);
            this.displayLevelContent(generatedData);
        }
    }
    
    /**
     * Generate procedural content for a level
     * @param {number} depth - The depth level
     * @returns {object} Level content data
     */
    generateLevelContent(depth) {
        const themes = [
            { title: 'The Surface', description: 'Where reality meets perception.' },
            { title: 'First Descent', description: 'Patterns begin to emerge.' },
            { title: 'The Echo Chamber', description: 'Reflections of reflections.' },
            { title: 'Fractal Dreams', description: 'Self-similarity in infinite forms.' },
            { title: 'The Void Between', description: 'Space folds upon itself.' },
            { title: 'Quantum Layers', description: 'Observation changes everything.' },
            { title: 'The Mirror World', description: 'What you see is what you are.' },
            { title: 'Infinity\'s Edge', description: 'Where endings become beginnings.' },
            { title: 'The Core', description: 'The heart of recursion pulses here.' },
            { title: 'Beyond the Limit', description: 'You\'ve gone further than most.' }
        ];
        
        const themeIndex = depth % themes.length;
        const theme = themes[themeIndex];
        
        return {
            depth: depth,
            title: theme.title,
            description: theme.description,
            puzzle: this.generatePuzzle(depth),
            message: `Level ${depth}: ${theme.title}`,
            color: this.getDepthColor(depth)
        };
    }
    
    /**
     * Generate a puzzle for the level
     * @param {number} depth - The depth level
     * @returns {object} Puzzle configuration
     */
    generatePuzzle(depth) {
        const puzzleTypes = ['sequence', 'pattern', 'memory'];
        const type = puzzleTypes[depth % puzzleTypes.length];
        
        const size = Math.min(3 + Math.floor(depth / 2), 9);
        const sequence = [];
        
        for (let i = 0; i < size; i++) {
            sequence.push((depth + i * (depth + 1)) % 10);
        }
        
        return {
            type: type,
            size: size,
            sequence: sequence,
            solved: this.puzzleStates.get(depth) || false
        };
    }
    
    /**
     * Get color for depth level
     * @param {number} depth - The depth level
     * @returns {string} CSS color value
     */
    getDepthColor(depth) {
        const colors = [
            '#6366f1', '#8b5cf6', '#a855f7', '#d946ef', '#ec4899',
            '#f43f5e', '#ef4444', '#f97316', '#eab308', '#22c55e'
        ];
        return colors[depth % colors.length];
    }
    
    /**
     * Display level content in the UI
     * @param {object} data - Level content data
     */
    displayLevelContent(data) {
        if (!this.elements.levelContent) return;
        
        this.elements.levelContent.innerHTML = `
            <h2>${data.title}</h2>
            <p>${data.description}</p>
            <p class="level-message">${data.message}</p>
        `;
        
        this.renderPuzzle(data.puzzle);
    }
    
    /**
     * Render puzzle interface
     * @param {object} puzzle - Puzzle configuration
     */
    renderPuzzle(puzzle) {
        if (!this.elements.puzzleArea) return;
        
        let puzzleHTML = '<div class="puzzle-container">';
        
        puzzle.sequence.forEach((num, index) => {
            const solvedClass = puzzle.solved ? 'solved' : '';
            puzzleHTML += `
                <div class="puzzle-piece ${solvedClass}" 
                     data-index="${index}" 
                     data-value="${num}"
                     onclick="window.recursiveWeb.handlePuzzleClick(${index}, ${num})">
                    ${num}
                </div>
            `;
        });
        
        puzzleHTML += '</div>';
        
        if (puzzle.solved) {
            puzzleHTML += '<p style="text-align: center; margin-top: 0.5rem; color: #22c55e;">✓ Puzzle Solved!</p>';
        }
        
        this.elements.puzzleArea.innerHTML = puzzleHTML;
    }
    
    /**
     * Handle puzzle piece click
     * @param {number} index - Piece index
     * @param {number} value - Piece value
     */
    handlePuzzleClick(index, value) {
        const levelData = this.levelData.get(this.currentDepth);
        if (!levelData || levelData.puzzle.solved) return;
        
        // Simple puzzle logic: click pieces in ascending order
        const expectedIndex = levelData.puzzle.sequence.indexOf(
            Math.min(...levelData.puzzle.sequence.filter((_, i) => {
                const piece = document.querySelector(`.puzzle-piece[data-index="${i}"]`);
                return !piece.classList.contains('clicked');
            }))
        );
        
        const piece = document.querySelector(`.puzzle-piece[data-index="${index}"]`);
        
        if (index === expectedIndex || !piece.classList.contains('clicked')) {
            piece.classList.add('clicked', 'solved');
            
            const allSolved = document.querySelectorAll('.puzzle-piece.solved').length === levelData.puzzle.sequence.length;
            
            if (allSolved) {
                levelData.puzzle.solved = true;
                this.puzzleStates.set(this.currentDepth, true);
                this.showNotification('Puzzle Solved! 🎉');
                this.renderPuzzle(levelData.puzzle);
            }
        }
    }
    
    /**
     * Render recursive frames with depth visualization
     */
    renderRecursiveFrames() {
        if (!this.elements.recursiveFrame) return;
        
        // Clear existing nested frames
        const existingNested = this.elements.recursiveFrame.querySelectorAll('.nested-frame');
        existingNested.forEach(frame => frame.remove());
        
        // Determine how many frames to render
        const framesToRender = Math.min(this.maxRenderedFrames, this.maxDepth - this.currentDepth);
        
        let container = this.elements.recursiveFrame;
        
        for (let i = 0; i < framesToRender; i++) {
            const frameDepth = this.currentDepth + i + 1;
            const nestedFrame = this.createNestedFrame(frameDepth, i);
            container.appendChild(nestedFrame);
            container = nestedFrame.querySelector('.nested-frame-container') || nestedFrame;
        }
        
        // Update frame class for color
        this.elements.recursiveFrame.className = `recursive-frame depth-${this.currentDepth % 10}`;
    }
    
    /**
     * Create a nested frame element
     * @param {number} depth - Frame depth
     * @param {number} nestLevel - Nesting level for scaling
     * @returns {HTMLElement} Nested frame element
     */
    createNestedFrame(depth, nestLevel) {
        const frame = document.createElement('div');
        frame.className = `nested-frame depth-${depth % 10}`;
        frame.style.transform = `scale(${Math.pow(this.scaleRatio, nestLevel)})`;
        frame.style.opacity = 1 - (nestLevel * 0.1);
        
        const levelData = this.levelData.get(depth) || this.generateLevelContent(depth);
        
        frame.innerHTML = `
            <div class="nested-header">Level ${depth}</div>
            <div class="nested-content">
                <strong>${levelData.title}</strong>
            </div>
            <div class="nested-frame-container"></div>
        `;
        
        return frame;
    }
    
    /**
     * Update UI elements
     */
    updateUI() {
        if (this.elements.currentDepth) {
            this.elements.currentDepth.textContent = this.currentDepth;
        }
        
        if (this.elements.maxDepthDisplay) {
            this.elements.maxDepthDisplay.textContent = this.maxDepth;
        }
        
        if (this.elements.maxDepthInput) {
            this.elements.maxDepthInput.value = this.maxDepth;
        }
        
        if (this.elements.btnBack) {
            this.elements.btnBack.disabled = this.history.length === 0;
        }
        
        // Update page title
        document.title = `Recursive Web - Level ${this.currentDepth}`;
    }
    
    /**
     * Animate depth transition
     */
    animateTransition() {
        if (!this.elements.recursiveContainer) return;
        
        this.elements.recursiveContainer.classList.add('depth-transition');
        setTimeout(() => {
            this.elements.recursiveContainer.classList.remove('depth-transition');
        }, 500);
    }
    
    /**
     * Show notification message
     * @param {string} message - Notification message
     */
    showNotification(message) {
        const notification = document.createElement('div');
        notification.className = 'notification';
        notification.textContent = message;
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }
    
    /**
     * Get current state for saving/sharing
     * @returns {object} Current state
     */
    getState() {
        return {
            currentDepth: this.currentDepth,
            maxDepth: this.maxDepth,
            history: [...this.history],
            puzzleStates: Object.fromEntries(this.puzzleStates)
        };
    }
    
    /**
     * Restore state from saved data
     * @param {object} state - Saved state
     */
    restoreState(state) {
        if (state.currentDepth !== undefined) this.currentDepth = state.currentDepth;
        if (state.maxDepth !== undefined) this.maxDepth = state.maxDepth;
        if (state.history) this.history = state.history;
        if (state.puzzleStates) {
            this.puzzleStates = new Map(Object.entries(state.puzzleStates));
        }
        
        this.loadLevel(this.currentDepth);
        this.renderRecursiveFrames();
        this.updateUI();
    }
}

// Initialize application when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.recursiveWeb = new RecursiveWeb({
        initialDepth: 0,
        maxDepth: 10,
        maxRenderedFrames: 5,
        scaleRatio: 0.8
    });
});

// Export for testing
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { RecursiveWeb };
}
