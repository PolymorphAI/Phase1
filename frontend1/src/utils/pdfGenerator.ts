import jsPDF from 'jspdf';
import html2canvas from 'html2canvas';
import { PolymerResponse } from '@/types';

interface PDFOptions {
  title?: string;
  includeStructures?: boolean;
  includeProperties?: boolean;
  includeNomenclature?: boolean;
}

export class PolymerPDFGenerator {
  private doc: jsPDF;
  private currentY: number = 20;
  private pageWidth: number;
  private pageHeight: number;
  private margin: number = 20;

  constructor() {
    this.doc = new jsPDF('p', 'mm', 'a4');
    this.pageWidth = this.doc.internal.pageSize.getWidth();
    this.pageHeight = this.doc.internal.pageSize.getHeight();
  }

  private addNewPage() {
    this.doc.addPage();
    this.currentY = 20;
  }

  private addTitle(title: string, fontSize: number = 20) {
    this.doc.setFontSize(fontSize);
    this.doc.setFont('helvetica', 'bold');
    this.doc.text(title, this.pageWidth / 2, this.currentY, { align: 'center' });
    this.currentY += 15;
  }

  private addSubtitle(subtitle: string, fontSize: number = 14) {
    this.doc.setFontSize(fontSize);
    this.doc.setFont('helvetica', 'bold');
    this.doc.text(subtitle, this.margin, this.currentY);
    this.currentY += 10;
  }

  private addText(text: string, fontSize: number = 12) {
    this.doc.setFontSize(fontSize);
    this.doc.setFont('helvetica', 'normal');
    
    // Check if we need a new page
    if (this.currentY > this.pageHeight - 30) {
      this.addNewPage();
    }
    
    this.doc.text(text, this.margin, this.currentY);
    this.currentY += 8;
  }

  private addPropertyRow(label: string, value: string | number) {
    const text = `${label}: ${value}`;
    this.addText(text);
  }

  private addTable(data: Array<{ label: string; value: string | number }>) {
    const colWidth = (this.pageWidth - 2 * this.margin) / 2;
    let x = this.margin;
    
    data.forEach((item, index) => {
      if (this.currentY > this.pageHeight - 40) {
        this.addNewPage();
        x = this.margin;
      }
      
      this.doc.setFontSize(10);
      this.doc.setFont('helvetica', 'bold');
      this.doc.text(item.label, x, this.currentY);
      
      this.doc.setFont('helvetica', 'normal');
      this.doc.text(String(item.value), x, this.currentY + 5);
      
      if (index % 2 === 1) {
        x = this.margin;
        this.currentY += 15;
      } else {
        x += colWidth;
      }
    });
    
    if (data.length % 2 === 1) {
      this.currentY += 15;
    }
  }

  private async captureMoleculeStructure(smiles: string): Promise<string | null> {
    try {
      // Create a temporary canvas element
      const canvas = document.createElement('canvas');
      canvas.width = 300;
      canvas.height = 200;
      canvas.style.position = 'absolute';
      canvas.style.left = '-9999px';
      document.body.appendChild(canvas);

      // Use SmilesDrawer to render the molecule
      if (window.SmilesDrawer) {
        const drawer = new window.SmilesDrawer.Drawer({
          bondThickness: 3,
          bondLength: 25,
          atomVisualization: 'default',
          terminalCarbons: true,
          explicitHydrogens: true,
          fontSize: 12,
          fontFamily: 'Arial, Helvetica, sans-serif'
        });

        const tree = window.SmilesDrawer.parse(smiles);
        drawer.draw(tree, canvas, 'light', false);
        
        // Convert canvas to data URL
        const dataURL = canvas.toDataURL('image/png');
        document.body.removeChild(canvas);
        return dataURL;
      }
      
      document.body.removeChild(canvas);
      return null;
    } catch (error) {
      console.error('Error capturing molecule structure:', error);
      return null;
    }
  }

  private async addMoleculeImage(dataURL: string, polymerName: string) {
    try {
      const img = new Image();
      img.src = dataURL;
      
      await new Promise((resolve, reject) => {
        img.onload = resolve;
        img.onerror = reject;
      });

      // Check if we need a new page
      if (this.currentY > this.pageHeight - 80) {
        this.addNewPage();
      }

      // Calculate image dimensions to fit on page
      const maxWidth = this.pageWidth - 2 * this.margin;
      const maxHeight = 60;
      const scale = Math.min(maxWidth / img.width, maxHeight / img.height);
      const width = img.width * scale;
      const height = img.height * scale;

      // Center the image
      const x = (this.pageWidth - width) / 2;
      
      this.doc.addImage(dataURL, 'PNG', x, this.currentY, width, height);
      this.currentY += height + 10;

      // Add polymer name below image
      this.doc.setFontSize(12);
      this.doc.setFont('helvetica', 'bold');
      this.doc.text(polymerName, this.pageWidth / 2, this.currentY, { align: 'center' });
      this.currentY += 10;
    } catch (error) {
      console.error('Error adding molecule image:', error);
      this.addText(`[Molecule structure for ${polymerName} could not be rendered]`);
    }
  }

  async generatePDF(polymers: PolymerResponse[], options: PDFOptions = {}) {
    const {
      title = 'PolyMorph-AI Generated Polymers Report',
      includeStructures = true,
      includeProperties = true,
      includeNomenclature = true
    } = options;

    // Add title page
    this.addTitle(title, 24);
    this.currentY += 10;
    
    this.addText(`Generated on: ${new Date().toLocaleDateString()} at ${new Date().toLocaleTimeString()}`);
    this.addText(`Total Polymers: ${polymers.length}`);
    this.addText(`Domain: ${this.getDomainFromPolymers(polymers)}`);
    
    // Add summary statistics
    this.currentY += 10;
    this.addSubtitle('Summary Statistics');
    
    const highDegradability = polymers.filter(p => p.degradability_score >= 0.8).length;
    const highSynthesizability = polymers.filter(p => p.synthesizability_score >= 0.8).length;
    const withKillSwitch = polymers.filter(p => p.has_kill_switch).length;
    
    this.addTable([
      { label: 'Total Polymers', value: polymers.length },
      { label: 'High Degradability (≥80%)', value: highDegradability },
      { label: 'High Synthesizability (≥80%)', value: highSynthesizability },
      { label: 'With Kill Switch', value: withKillSwitch },
      { label: 'Average Degradability', value: `${(polymers.reduce((sum, p) => sum + p.degradability_score, 0) / polymers.length * 100).toFixed(1)}%` },
      { label: 'Average Synthesizability', value: `${(polymers.reduce((sum, p) => sum + p.synthesizability_score, 0) / polymers.length * 100).toFixed(1)}%` }
    ]);

    // Add individual polymer details
    this.currentY += 10;
    this.addSubtitle('Polymer Details');

    for (let i = 0; i < polymers.length; i++) {
      const polymer = polymers[i];
      
      // Check if we need a new page
      if (this.currentY > this.pageHeight - 100) {
        this.addNewPage();
      }

      // Add polymer number
      this.doc.setFontSize(14);
      this.doc.setFont('helvetica', 'bold');
      this.doc.text(`Polymer ${i + 1}`, this.margin, this.currentY);
      this.currentY += 8;

      // Add molecular structure if requested
      if (includeStructures) {
        const structureDataURL = await this.captureMoleculeStructure(polymer.smiles);
        if (structureDataURL) {
          await this.addMoleculeImage(structureDataURL, polymer.nomenclature?.name || `Polymer ${i + 1}`);
        }
      }

      // Add properties
      if (includeProperties) {
        this.addSubtitle('Properties');
        this.addPropertyRow('Molecular Formula', polymer.nomenclature?.formula || 'Unknown');
        this.addPropertyRow('Degradability Score', `${(polymer.degradability_score * 100).toFixed(1)}%`);
        this.addPropertyRow('Synthesizability Score', `${(polymer.synthesizability_score * 100).toFixed(1)}%`);
        this.addPropertyRow('Kill Switch', polymer.has_kill_switch ? 'Present' : 'Not Detected');
        this.addPropertyRow('SMILES', polymer.smiles);
      }

      // Add nomenclature details
      if (includeNomenclature && polymer.nomenclature) {
        this.addSubtitle('Nomenclature');
        this.addPropertyRow('Name', polymer.nomenclature.name);
        this.addPropertyRow('Structure Type', polymer.nomenclature.structure_type);
        this.addPropertyRow('Functional Groups', polymer.nomenclature.functional_groups.join(', '));
      }

      // Add molecular properties
      if (polymer.visualization) {
        this.addSubtitle('Molecular Properties');
        this.addTable([
          { label: 'Molecular Weight', value: `${polymer.visualization.molecular_weight.toFixed(2)} g/mol` },
          { label: 'Number of Rings', value: polymer.visualization.num_rings },
          { label: 'Rotatable Bonds', value: polymer.visualization.num_rotatable_bonds },
          { label: 'H-bond Donors', value: polymer.visualization.num_h_donors },
          { label: 'H-bond Acceptors', value: polymer.visualization.num_h_acceptors }
        ]);
      }

      // Add separator between polymers
      this.currentY += 10;
      this.doc.setDrawColor(200, 200, 200);
      this.doc.line(this.margin, this.currentY, this.pageWidth - this.margin, this.currentY);
      this.currentY += 15;
    }

    return this.doc;
  }

  private getDomainFromPolymers(polymers: PolymerResponse[]): string {
    // This is a simplified approach - in a real app, you might want to store domain info
    return 'Multiple Domains';
  }

  async downloadPDF(polymers: PolymerResponse[], filename: string = 'polymorph-polymers-report.pdf') {
    try {
      const doc = await this.generatePDF(polymers);
      doc.save(filename);
    } catch (error) {
      console.error('Error generating PDF:', error);
      throw error;
    }
  }
}

// Helper function to generate and download PDF
export const downloadPolymersPDF = async (polymers: PolymerResponse[], filename?: string) => {
  const generator = new PolymerPDFGenerator();
  await generator.downloadPDF(polymers, filename);
}; 