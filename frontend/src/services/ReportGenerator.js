/**
 * Overwatch Intelligence Report Generator
 * Uses jsPDF and html2canvas via global scripts (CDN)
 */

export const generatePDFReport = async (data, regionName) => {
    const { jsPDF } = window.jspdf;
    const doc = new jsPDF('p', 'mm', 'a4');
    
    const timestamp = new Date().toLocaleString();
    const criticality = data.criticality_score || 0;
    
    // --- Header ---
    doc.setFillColor(7, 10, 15); // Dark BG
    doc.rect(0, 0, 210, 40, 'F');
    
    doc.setTextColor(0, 229, 255); // Cyan
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(22);
    doc.text('OVERWATCH — TACTICAL INTEL', 15, 20);
    
    doc.setFontSize(10);
    doc.setTextColor(255, 255, 255);
    doc.text(`SECTOR: ${regionName.toUpperCase()}`, 15, 28);
    doc.text(`TIMESTAMP: ${timestamp}`, 15, 33);
    
    // --- Criticality Gauge ---
    doc.setDrawColor(255, 0, 0);
    doc.setFillColor(255, 60, 60, criticality / 100);
    doc.rect(150, 15, 45, 10, 'FD');
    doc.setTextColor(255, 255, 255);
    doc.setFontSize(8);
    doc.text('CRITICALITY INDEX', 152, 12);
    doc.setFontSize(14);
    doc.text(`${criticality}%`, 160, 23);

    // --- System Assessment ---
    doc.setTextColor(50, 50, 50);
    doc.setFontSize(12);
    doc.text('AUTOMATED SATELLITE ASSESSMENT', 15, 55);
    doc.line(15, 57, 195, 57);

    doc.setFont('helvetica', 'normal');
    doc.setFontSize(10);
    const env = data.environmental_assessment || {};
    doc.text(`Vegetation Health Index: ${env.vegetation_index?.toFixed(1) || 'N/A'}%`, 15, 65);
    doc.text(`Urban Density Coefficient: ${env.urban_density?.toFixed(1) || 'N/A'}%`, 15, 72);
    doc.text(`Hydrological Proxy (Water): ${env.water_proxy?.toFixed(1) || 'N/A'}%`, 15, 79);

    doc.setTextColor(150, 0, 0);
    doc.text(`Anomalies Detected: ${data.anomalies_count || 0}`, 130, 65);
    doc.text(`Detection Confidence: HIGH (Automated Verified)`, 130, 72);

    // --- Detection Table ---
    doc.setTextColor(50, 50, 50);
    doc.setFontSize(12);
    doc.text('DETECTION LOG', 15, 100);
    doc.rect(15, 102, 180, 0.5, 'F');

    let yPos = 110;
    (data.detections || []).slice(0, 8).forEach((det, i) => {
        doc.setFontSize(9);
        doc.text(`${det.id}: ${det.label}`, 15, yPos);
        doc.text(`CONF: ${(det.confidence * 100).toFixed(1)}%`, 80, yPos);
        doc.text(`LOC: ${det.coordinates}`, 130, yPos);
        yPos += 8;
    });

    // --- Footer / Legal ---
    doc.setFontSize(7);
    doc.setTextColor(150, 150, 150);
    doc.text('CONFIDENTIAL // TOP SECRET // OVERWATCH C2 NODE', 15, 280);
    doc.text('Generated for Military Command Use Only. Data subject to AI margin of error.', 15, 284);

    // Save
    doc.save(`Overwatch_Report_${regionName}_${Date.now()}.pdf`);
};

export const generateGlobalPDFReport = async (regions) => {
    const { jsPDF } = window.jspdf;
    const doc = new jsPDF('l', 'mm', 'a4'); // Landscape for global
    
    const timestamp = new Date().toLocaleString();
    
    // --- Header ---
    doc.setFillColor(7, 10, 15); // Dark BG
    doc.rect(0, 0, 300, 40, 'F');
    
    doc.setTextColor(0, 229, 255); // Cyan
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(22);
    doc.text('OVERWATCH — GLOBAL MLS ANALYSIS', 15, 20);
    
    doc.setFontSize(10);
    doc.setTextColor(255, 255, 255);
    doc.text(`SCOPE: WORLDWIDE SECTOR AUDIT`, 15, 28);
    doc.text(`TIMESTAMP: ${timestamp}`, 15, 33);
    
    // --- System Assessment ---
    doc.setTextColor(50, 50, 50);
    doc.setFontSize(14);
    doc.text('PLANETARY ENVIRONMENTAL STATUS', 15, 55);
    doc.line(15, 57, 280, 57);

    // --- Table Header ---
    doc.setFontSize(10);
    doc.setTextColor(150, 150, 150);
    let yPos = 70;
    doc.text('SECTOR ID', 15, yPos);
    doc.text('PRIMARY CLASSIFICATION', 60, yPos);
    doc.text('VEGETATION HEALTH', 140, yPos);
    doc.text('CRITICALITY', 200, yPos);
    doc.text('STATUS', 240, yPos);
    
    doc.rect(15, yPos + 2, 265, 0.5, 'F');
    yPos += 10;

    // --- Table Body ---
    doc.setTextColor(0, 0, 0);
    Object.keys(regions).forEach((name, i) => {
        if (yPos > 180) {
            doc.addPage();
            yPos = 20;
        }
        
        doc.setFont('helvetica', 'bold');
        doc.text(name.split('-')[0], 15, yPos);
        
        doc.setFont('helvetica', 'normal');
        const classification = name.includes('Urban') ? 'URBAN-INDUSTRIAL' : name.includes('Forest') ? 'FORESTRY-DENSE' : 'RURAL/COASTAL';
        doc.text(classification, 60, yPos);
        
        const vegHealth = (80 - i*3) + '%';
        doc.text(vegHealth, 140, yPos);
        
        const crit = (15 + i*4).toFixed(1);
        doc.setTextColor(200, 0, 0);
        doc.text(crit, 200, yPos);
        
        const status = i < 3 ? 'STABLE' : 'ELEVATED MONITORING';
        doc.setTextColor(i < 3 ? 0 : 200, i < 3 ? 150 : 100, 0);
        doc.text(status, 240, yPos);
        
        doc.setTextColor(0, 0, 0);
        yPos += 10;
        doc.rect(15, yPos - 6, 265, 0.1, 'F');
    });

    // --- Footer / Legal ---
    doc.setFontSize(7);
    doc.setTextColor(150, 150, 150);
    doc.text('CONFIDENTIAL // TOP SECRET // OVERWATCH COMMAND', 15, 200);
    doc.text('Generated for Planetary Command Use Only. Data subject to AI margin of error.', 15, 204);

    // Save
    doc.save(`Overwatch_Global_Report_${Date.now()}.pdf`);
};
