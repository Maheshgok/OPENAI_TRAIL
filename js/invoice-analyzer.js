// Invoice Analyzer API functions
const InvoiceAnalyzer = {
    serviceUrl: 'https://image-analyzer-cors-545188726513.asia-south1.run.app',
    
    async analyzeImage(file) {
        const formData = new FormData();
        formData.append('image', file);
        
        try {
            console.log('Sending request to:', this.serviceUrl);
            const response = await fetch(`${this.serviceUrl}/analyze-image`, {
                method: 'POST',
                body: formData,
                // Add CORS headers for testing
                headers: {
                    'Origin': window.location.origin
                }
            });
            
            console.log('Response status:', response.status);
            
            if (!response.ok) {
                const errorText = await response.text();
                throw new Error(`HTTP error! status: ${response.status}, message: ${errorText}`);
            }
            
            const result = await response.json();
            console.log('Response received:', result);
            return result;
        } catch (error) {
            console.error('Invoice analysis failed:', error);
            throw error;
        }
    },
    
    async analyzeImageBase64(base64Image, filename) {
        const requestData = {
            image: base64Image,
            filename: filename || 'uploaded-image.jpg'
        };
        
        try {
            console.log('Sending base64 request to:', this.serviceUrl);
            const response = await fetch(`${this.serviceUrl}/analyze-image`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Origin': window.location.origin
                },
                body: JSON.stringify(requestData)
            });
            
            console.log('Response status:', response.status);
            
            if (!response.ok) {
                const errorText = await response.text();
                throw new Error(`HTTP error! status: ${response.status}, message: ${errorText}`);
            }
            
            const result = await response.json();
            console.log('Response received:', result);
            return result;
        } catch (error) {
            console.error('Invoice analysis failed:', error);
            throw error;
        }
    },
    
    async healthCheck() {
        try {
            const response = await fetch(`${this.serviceUrl}/health`);
            return await response.json();
        } catch (error) {
            console.error('Health check failed:', error);
            throw error;
        }
    },
    
    formatInvoiceData(response) {
        if (response.openai_response && response.openai_response.content) {
            try {
                return JSON.parse(response.openai_response.content);
            } catch (e) {
                console.warn('Could not parse OpenAI response as JSON:', e);
                return response.openai_response.content;
            }
        }
        return null;
    },
    
    // Convert file to base64 for JSON API
    fileToBase64(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.readAsDataURL(file);
            reader.onload = () => {
                // Remove the data URL prefix to get just the base64 string
                const base64 = reader.result.split(',')[1];
                resolve(base64);
            };
            reader.onerror = error => reject(error);
        });
    }
};