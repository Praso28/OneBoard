/**
 * @fileoverview Static data model for core application content.
 * This module provides structured data for the Mission Statement, Contact Details, and Key Programs.
 * Using a dedicated file keeps the components clean and makes data updates straightforward.
 */

// --- Mission Statement Data ---
const missionStatement = {
    title: "Our Guiding Mission",
    subtitle: "Empowering communities through technology and sustainable development.",
    content: "We strive to bridge the digital divide by providing accessible technology solutions and educational programs that uplift individuals and communities worldwide. Our commitment is to sustainable growth and human potential.",
    // Example expansion point: Add a call-to-action image URL or icon.
};

// --- Contact Details Data ---
const contactDetails = {
    companyName: "OneBoard Innovations",
    address: {
        line1: "123 Tech Drive",
        line2: "Suite 400, Cityville, ST 90210",
    },
    phone: "+1 (555) 123-4567",
    email: "info@oneboard.com",
    socialMedia: {
        facebook: "/oneboard",
        twitter: "@oneboard",
        linkedin: "/company/oneboard-innovations",
    },
    hours: "Monday - Friday, 9:00 AM - 5:00 PM PST",
};

// --- Key Program Data ---
/**
 * @typedef {object} Program
 * @property {string} id - Unique identifier for the program.
 * @property {string} name - The public name of the program.
 * @property {string} description - Detailed description of the program's goals and impact.
 * @property {string} slug - URL-friendly slug for navigation.
 * @property {string} iconName - Placeholder for an icon library name (e.g., 'leaf', 'server').
 */

const keyPrograms = [
    {
        id: "agri-tech",
        name: "Agri-Tech Solutions",
        description: "Implementing smart farming technologies to boost yields and ensure sustainable food production in rural areas.",
        slug: "agritech",
        iconName: "🌱",
    },
    {
        id: "ed-connect",
        name: "Education Connect",
        description: "Providing remote learning platforms and digital literacy training to students and educators globally.",
        slug: "edconnect",
        iconName: "📚",
    },
    {
        id: "health-reach",
        name: "Health Outreach Program",
        description: "Delivering telemedicine services and essential health education to underserved populations.",
        slug: "healthreach",
        iconName: "🩺",
    },
    {
        id: "green-future",
        name: "Green Future Initiative",
        description: "Focusing on renewable energy adoption and waste management systems in developing economies.",
        slug: "greenfuture",
        iconName: "🌎",
    },
];

/**
 * Exported structured data for application consumption.
 * Components consuming this data should be mindful of required props/structure.
 */
export const coreData = {
    mission: missionStatement,
    contact: contactDetails,
    programs: keyPrograms,
};

// Optional: Export individual items if components prefer direct imports
export const getMissionStatement = () => missionStatement;
export const getContactDetails = () => contactDetails;
export const getKeyPrograms = () => keyPrograms;
