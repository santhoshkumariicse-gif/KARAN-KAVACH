let currentEventSource = null;
let activeJobCount = 0;

document.addEventListener('DOMContentLoaded', () => {
    const btnStart = document.getElementById('btn-start-job');
    btnStart.addEventListener('click', startNewJob);
});

async function startNewJob() {
    const targetInput = document.getElementById('target-input').value;
    
    try {
        const response = await fetch('/api/v1/jobs', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ target_id: targetInput })
        });
        
        const job = await response.json();
        
        // Update dashboard
        activeJobCount++;
        document.getElementById('active-jobs-count').textContent = activeJobCount;
        document.getElementById('current-job-id').textContent = `Job ID: ${job.job_id}`;
        
        // Reset pipeline UI
        document.querySelectorAll('.stage').forEach(el => {
            el.classList.remove('active', 'completed');
        });
        
        // Clear timeline
        const timeline = document.getElementById('event-timeline');
        timeline.innerHTML = '';
        
        // Start streaming events
        streamJobEvents(job.job_id);
        
    } catch (error) {
        console.error("Failed to start job", error);
        alert("Failed to start job");
    }
}

function streamJobEvents(jobId) {
    if (currentEventSource) {
        currentEventSource.close();
    }
    
    currentEventSource = new EventSource(`/api/v1/jobs/${jobId}/stream`);
    
    currentEventSource.addEventListener('STATE_CHANGED', (e) => {
        const data = JSON.parse(e.data);
        const payload = data.payload;
        
        addTimelineEvent('STATE_CHANGED', data.timestamp, `State changed to ${payload.to}`);
        updatePipeline(payload.from, payload.to);
        
        if (payload.to === 'COMPLETED' || payload.to === 'FAILED') {
            activeJobCount--;
            document.getElementById('active-jobs-count').textContent = activeJobCount;
        }
    });
    
    currentEventSource.addEventListener('JOB_CREATED', (e) => {
        const data = JSON.parse(e.data);
        addTimelineEvent('JOB_CREATED', data.timestamp, `Target: ${data.payload.target_id}`);
    });
    
    currentEventSource.addEventListener('FINDING_CREATED', (e) => {
        const data = JSON.parse(e.data);
        addTimelineEvent('FINDING_CREATED', data.timestamp, `Discovered vulnerability: ${data.payload.finding_id}`);
    });
    
    currentEventSource.addEventListener('CLOSE', (e) => {
        currentEventSource.close();
    });
}

function updatePipeline(oldState, newState) {
    // Map backend states to pipeline stages
    const oldStageEl = document.getElementById(`stage-${oldState}`);
    if (oldStageEl) {
        oldStageEl.classList.remove('active');
        oldStageEl.classList.add('completed');
    }
    
    const newStageEl = document.getElementById(`stage-${newState}`);
    if (newStageEl) {
        newStageEl.classList.add('active');
    }
}

function addTimelineEvent(type, timestamp, message) {
    const timeline = document.getElementById('event-timeline');
    
    const timeStr = new Date(timestamp).toLocaleTimeString();
    
    const eventHTML = `
        <div class="event-item">
            <div class="event-time">${timeStr}</div>
            <div class="event-content">
                <div class="event-type">${type}</div>
                <div class="event-payload">${message}</div>
            </div>
        </div>
    `;
    
    // Prepend to show newest at top
    timeline.insertAdjacentHTML('afterbegin', eventHTML);
}
