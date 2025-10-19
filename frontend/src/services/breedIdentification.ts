import breedsData from '../data/breeds.json';
const API_BASE = 'http://127.0.0.1:5000';

export interface BreedData {
  description: string;
  purpose: string;
  milk_yield: string;
  region: string;
  physical_traits: string;
  management_tips: string;
}

export interface IdentificationResult {
  breedName: string;
  description: string;
  purpose: string;
  milkYield: string;
  region: string;
  physicalTraits: string;
  managementTips: string;
  confidence: number;
}

// Real model prediction via backend API
const predictBreed = async (imageFile: File): Promise<{ breedName: string; confidence: number }> => {
  const formData = new FormData();
  formData.append('image', imageFile);

  const response = await fetch(`${API_BASE}/api/predict`, {
    method: 'POST',
    body: formData
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || 'Prediction request failed');
  }

  const data = await response.json();
  if (!data.success) {
    throw new Error(data.error || 'Prediction failed');
  }

  return {
    breedName: data.prediction.breedName,
    confidence: data.prediction.confidence
  };
};

export const identifyBreed = async (imageFile: File): Promise<IdentificationResult> => {
  try {
    // Get prediction from model
    const prediction = await predictBreed(imageFile);
    
    // Find breed data
    const breedData = breedsData[prediction.breedName as keyof typeof breedsData];
    
    if (!breedData) {
      throw new Error('Breed not found in database');
    }
    
    // Format result
    const result: IdentificationResult = {
      breedName: prediction.breedName,
      description: breedData.description,
      purpose: breedData.purpose,
      milkYield: breedData.milk_yield,
      region: breedData.region,
      physicalTraits: breedData.physical_traits,
      managementTips: breedData.management_tips,
      confidence: Math.round(prediction.confidence * 100)
    };
    
    return result;
  } catch (error) {
    console.error('Error identifying breed:', error);
    throw new Error('Failed to identify breed. Please try again.');
  }
};

// Function to get all breeds (for potential future use)
export const getAllBreeds = () => {
  return breedsData;
};