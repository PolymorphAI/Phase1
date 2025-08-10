import { DomainConfig } from '@/types';

export const DOMAIN_CONFIGS: Record<string, DomainConfig> = {
  agriculture: {
    name: 'Agriculture',
    description: 'Polymers designed for agricultural applications with pH, temperature, and microbial triggers',
    icon: '🌾',
    color: 'emerald',
    triggers: [
      { value: 'pH < 5', label: 'Low pH (< 5)' },
      { value: 'temperature > 30', label: 'High Temperature (> 30°C)' },
      { value: 'microbial_presence', label: 'Microbial Presence' }
    ]
  },
  water: {
    name: 'Water Management',
    description: 'Polymers for water treatment and environmental applications',
    icon: '💧',
    color: 'blue',
    triggers: [
      { value: 'pH > 8', label: 'High pH (> 8)' },
      { value: 'UV_light', label: 'UV Light Exposure' },
      { value: 'oxidation', label: 'Oxidative Environment' }
    ]
  },
  urban: {
    name: 'Urban Planning',
    description: 'Polymers for urban infrastructure and construction materials',
    icon: '🏗️',
    color: 'slate',
    triggers: [
      { value: 'temperature > 40', label: 'High Temperature (> 40°C)' },
      { value: 'mechanical_stress', label: 'Mechanical Stress' },
      { value: 'moisture', label: 'Moisture Exposure' }
    ]
  }
};

export const SCORE_COLORS = {
  excellent: 'text-emerald-600',
  good: 'text-teal-600',
  moderate: 'text-lime-600',
  poor: 'text-red-600'
};

export const SCORE_THRESHOLDS = {
  excellent: 0.8,
  good: 0.6,
  moderate: 0.4
};

export const getScoreColor = (score: number) => {
  if (score >= SCORE_THRESHOLDS.excellent) return SCORE_COLORS.excellent;
  if (score >= SCORE_THRESHOLDS.good) return SCORE_COLORS.good;
  if (score >= SCORE_THRESHOLDS.moderate) return SCORE_COLORS.moderate;
  return SCORE_COLORS.poor;
};

export const getScoreLabel = (score: number) => {
  if (score >= SCORE_THRESHOLDS.excellent) return 'Excellent';
  if (score >= SCORE_THRESHOLDS.good) return 'Good';
  if (score >= SCORE_THRESHOLDS.moderate) return 'Moderate';
  return 'Poor';
}; 