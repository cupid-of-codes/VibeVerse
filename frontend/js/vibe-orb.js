/**
 * VibeVerse AI — Data-Driven Vibe Orb Visualizer
 * HTML5 Canvas animation driven directly by calculated acoustic and personality metrics.
 */

export class VibeOrb {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        if (!this.canvas) return;
        this.ctx = this.canvas.getContext('2d');
        this.time = 0;
        this.animationId = null;

        // Visual parameters
        this.energy = 0.5;
        this.valence = 0.5;
        this.diversity = 0.4;
        this.primaryColor = '#A78BFA';
        this.secondaryColor = '#4DEBFF';

        this.initCanvas();
        this.startLoop();
    }

    initCanvas() {
        const dpr = window.devicePixelRatio || 1;
        const rect = this.canvas.getBoundingClientRect();
        this.width = rect.width || 140;
        this.height = rect.height || 140;
        this.canvas.width = this.width * dpr;
        this.canvas.height = this.height * dpr;
        this.ctx.scale(dpr, dpr);
    }

    updateData(profile) {
        if (!profile) return;
        this.energy = profile.energy || 0.5;
        this.valence = profile.valence || 0.5;
        this.diversity = profile.diversity_score || 0.4;

        // Shift color palette according to valence and energy
        if (this.valence > 0.6) {
            this.primaryColor = '#E879F9'; // Magenta
            this.secondaryColor = '#F4C77A'; // Warm Gold
        } else if (this.energy > 0.7) {
            this.primaryColor = '#A78BFA'; // Violet
            this.secondaryColor = '#4DEBFF'; // Cyan
        } else {
            this.primaryColor = '#6366F1'; // Indigo
            this.secondaryColor = '#06B6D4'; // Cool Cyan
        }
    }

    startLoop() {
        const render = () => {
            this.draw();
            this.animationId = requestAnimationFrame(render);
        };
        render();
    }

    draw() {
        const { ctx, width, height } = this;
        ctx.clearRect(0, 0, width, height);

        const cx = width / 2;
        const cy = height / 2;
        const speed = 0.02 + this.energy * 0.035;
        this.time += speed;

        const baseRadius = width * 0.32;
        const numNodes = Math.max(3, Math.round(this.diversity * 8));

        // Outer cosmic aura
        const auraGrad = ctx.createRadialGradient(cx, cy, baseRadius * 0.5, cx, cy, baseRadius * 1.6);
        auraGrad.addColorStop(0, this.primaryColor + '44');
        auraGrad.addColorStop(0.6, this.secondaryColor + '22');
        auraGrad.addColorStop(1, 'transparent');
        ctx.fillStyle = auraGrad;
        ctx.beginPath();
        ctx.arc(cx, cy, baseRadius * 1.5, 0, Math.PI * 2);
        ctx.fill();

        // Pulsing Wave Shell
        ctx.beginPath();
        for (let i = 0; i <= Math.PI * 2; i += 0.05) {
            const wave = Math.sin(i * numNodes + this.time * 2) * (4 + this.energy * 10);
            const r = baseRadius + wave;
            const x = cx + Math.cos(i) * r;
            const y = cy + Math.sin(i) * r;
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }
        ctx.closePath();

        // Core Gradient
        const coreGrad = ctx.createLinearGradient(cx - baseRadius, cy - baseRadius, cx + baseRadius, cy + baseRadius);
        coreGrad.addColorStop(0, this.primaryColor);
        coreGrad.addColorStop(1, this.secondaryColor);
        ctx.fillStyle = coreGrad;
        ctx.fill();

        // Inner glowing core
        ctx.beginPath();
        ctx.arc(cx, cy, baseRadius * 0.65, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(255, 255, 255, 0.25)';
        ctx.fill();
    }

    destroy() {
        if (this.animationId) {
            cancelAnimationFrame(this.animationId);
        }
    }
}
