export const API_BASE_URL = 'http://localhost:8000';
const API_URL = API_BASE_URL;

const getHeaders = () => ({
    'Content-Type': 'application/json',
    'Authorization': 'Bearer oneboard_admin_secret'
});

export const createProject = async (name, description) => {
    const res = await fetch(`${API_URL}/projects/`, {
        method: 'POST',
        headers: getHeaders(),
        body: JSON.stringify({ name, description })
    });
    if (!res.ok) throw new Error("Failed to create project");
    return res.json();
};

export const submitDiscovery = async (projectId, message) => {
    const res = await fetch(`${API_URL}/projects/${projectId}/discovery`, {
        method: 'POST',
        headers: getHeaders(),
        body: JSON.stringify({ message })
    });
    if (!res.ok) throw new Error("Failed to submit discovery message");
    return res.json();
};

export const createConstitution = async (constitutionData) => {
    const res = await fetch(`${API_URL}/constitutions/`, {
        method: 'POST',
        headers: getHeaders(),
        body: JSON.stringify(constitutionData)
    });
    if (!res.ok) {
        const errBody = await res.text();
        console.error("Backend Error:", errBody);
        throw new Error("Failed to create constitution: " + errBody);
    }
    return res.json();
};

export const approveConstitution = async (constitutionId) => {
    const res = await fetch(`${API_URL}/constitutions/${constitutionId}/approve`, {
        method: 'POST',
        headers: getHeaders()
    });
    if (!res.ok) throw new Error("Failed to approve constitution");
    return res.json();
};

export const submitStrategyAudit = async (projectId) => {
    const res = await fetch(`${API_URL}/projects/${projectId}/strategy_audit`, {
        method: 'POST',
        headers: getHeaders()
    });
    if (!res.ok) throw new Error("Failed to submit strategy audit");
    return res.json();
};

export const generatePlan = async (projectId) => {
    const res = await fetch(`${API_URL}/projects/${projectId}/plan`, {
        method: 'POST',
        headers: getHeaders()
    });
    if (!res.ok) throw new Error("Failed to generate project plan");
    return res.json();
};

export const getMilestones = async (projectId) => {
    const res = await fetch(`${API_URL}/projects/${projectId}/milestones`, { headers: getHeaders() });
    if (!res.ok) throw new Error("Failed to fetch milestones");
    return res.json();
};

export const getTasks = async (milestoneId) => {
    const res = await fetch(`${API_URL}/milestones/${milestoneId}/tasks`, { headers: getHeaders() });
    if (!res.ok) throw new Error("Failed to fetch tasks");
    return res.json();
};

export const getDashboardData = async (projectId) => {
    const res = await fetch(`${API_URL}/projects/${projectId}/dashboard`, { headers: getHeaders() });
    if (!res.ok) throw new Error("Failed to fetch dashboard data");
    return res.json();
};

export const createTask = async (taskData) => {
    const res = await fetch(`${API_URL}/tasks/`, {
        method: 'POST',
        headers: getHeaders(),
        body: JSON.stringify(taskData)
    });
    if (!res.ok) throw new Error("Failed to create task");
    return res.json();
};

export const getArtifact = async (artifactId) => {
    const res = await fetch(`${API_URL}/artifacts/${artifactId}`, { headers: getHeaders() });
    if (!res.ok) throw new Error("Failed to fetch artifact");
    return res.json();
};

export const reviewArtifact = async (artifactId, status, comments) => {
    const res = await fetch(`${API_URL}/artifacts/${artifactId}/review`, {
        method: 'POST',
        headers: getHeaders(),
        body: JSON.stringify({ status, comments })
    });
    if (!res.ok) throw new Error("Failed to submit artifact review");
    return res.json();
};

export const approveMilestone = async (milestoneId) => {
    const res = await fetch(`${API_URL}/milestones/${milestoneId}/approve`, {
        method: 'POST',
        headers: getHeaders()
    });
    if (!res.ok) throw new Error("Failed to approve milestone");
    return res.json();
};

export const getConfigs = async () => {
    const res = await fetch(`${API_URL}/config`, { headers: getHeaders() });
    if (!res.ok) throw new Error("Failed to fetch configs");
    return res.json();
};

export const updateConfig = async (configData) => {
    const res = await fetch(`${API_URL}/config`, {
        method: 'POST',
        headers: getHeaders(),
        body: JSON.stringify(configData)
    });
    if (!res.ok) throw new Error("Failed to update config");
    return res.json();
};

export const getArtifacts = async (projectId) => {
    const res = await fetch(`${API_URL}/projects/${projectId}/artifacts`, { headers: getHeaders() });
    if (!res.ok) throw new Error("Failed to fetch artifacts");
    return res.json();
};

export const getProjectEvents = async (projectId) => {
    const res = await fetch(`${API_URL}/projects/${projectId}/events`, { headers: getHeaders() });
    if (!res.ok) throw new Error("Failed to fetch events");
    return res.json();
};

export const refineProject = async (projectId) => {
    const res = await fetch(`${API_URL}/projects/${projectId}/refine`, {
        method: 'POST',
        headers: getHeaders()
    });
    if (!res.ok) throw new Error("Failed to refine project");
    return res.json();
};

export const ratifyProject = async (projectId) => {
    const res = await fetch(`${API_URL}/projects/${projectId}/ratify`, {
        method: 'POST',
        headers: getHeaders()
    });
    if (!res.ok) throw new Error("Failed to ratify project");
    return res.json();
};
