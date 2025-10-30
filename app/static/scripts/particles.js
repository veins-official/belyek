const canvas = document.getElementById("particles");
canvas.width  = document.body.clientWidth;
canvas.height = document.body.clientHeight;
const context = canvas.getContext("2d");
const particles_count = 10;
const particles = [];


window.addEventListener('resize', function(event) {
    canvas.height = document.body.clientHeight;
    canvas.width  = document.body.clientWidth;
});


class Particle {
    constructor() {
        this.x = 100 * Math.random();
        this.y = 100 * Math.random();
        this.velocity = 0.1 * Math.random() + 0.1;
        this.size = 10 + 40 * Math.random();
        this.alpha = 10;
    }

    draw(context) {
        context.beginPath();
        context.fillStyle = "rgb(255, 255, 255)";

        this.alpha = this.y / 100;
        if(this.alpha > 0.5) this.alpha = 0.5;
        if(this.alpha < 0) this.alpha = 0;
        context.globalAlpha = 0.5 - this.alpha;

        context.roundRect(this.x * (canvas.width / 100), this.y * (canvas.height / 100), this.size, this.size, 10);
        context.fill();
    }

    update() {
        this.y += this.velocity;
        if (this.y > 100) {
            this.x = 100 * Math.random();
            this.y = -this.size;
        }
    }
}


function loop() {
    context.clearRect(0, 0, canvas.width, canvas.height)

    particles.forEach((particle) => {
        particle.update();
        particle.draw(context);
    })

    requestAnimationFrame(loop);
}


for(let i = 0; i < particles_count; i++) particles.push(new Particle());

loop();
