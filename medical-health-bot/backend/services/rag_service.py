"""
RAG (Retrieval Augmented Generation) Service
Implements document processing and retrieval for medical chatbot
"""

import os
import json
from typing import Dict, List, Tuple, Any
import re
from collections import Counter
import math


class SimpleVectorStore:
    """Simple TF-IDF based vector store for document retrieval"""
    
    def __init__(self):
        self.documents = []
        self.doc_vectors = []
        self.vocabulary = set()
        self.idf = {}
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization"""
        text = text.lower()
        words = re.findall(r'\b\w+\b', text)
        return [w for w in words if len(w) > 2]
    
    def _calculate_tf(self, tokens: List[str]) -> Dict[str, float]:
        """Calculate term frequency"""
        tf = {}
        total = len(tokens)
        for token in tokens:
            tf[token] = tf.get(token, 0) + 1
        for token in tf:
            tf[token] = tf[token] / total if total > 0 else 0
        return tf
    
    def _calculate_idf(self):
        """Calculate inverse document frequency"""
        num_docs = len(self.documents)
        doc_frequency = Counter()
        
        for doc in self.documents:
            tokens = set(self._tokenize(doc["content"]))
            doc_frequency.update(tokens)
        
        for token, count in doc_frequency.items():
            self.idf[token] = math.log(num_docs / count) if count > 0 else 0
    
    def _get_tfidf_vector(self, tokens: List[str]) -> Dict[str, float]:
        """Calculate TF-IDF vector"""
        tf = self._calculate_tf(tokens)
        tfidf = {}
        for token, freq in tf.items():
            tfidf[token] = freq * self.idf.get(token, 0)
        return tfidf
    
    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        """Calculate cosine similarity between two vectors"""
        all_terms = set(vec1.keys()) | set(vec2.keys())
        
        if not all_terms:
            return 0
        
        dot_product = sum(vec1.get(t, 0) * vec2.get(t, 0) for t in all_terms)
        mag1 = math.sqrt(sum(v**2 for v in vec1.values()))
        mag2 = math.sqrt(sum(v**2 for v in vec2.values()))
        
        if mag1 * mag2 == 0:
            return 0
        
        return dot_product / (mag1 * mag2)
    
    def add_document(self, doc_id: str, content: str, metadata: Dict = None):
        """Add document to store"""
        self.documents.append({
            "id": doc_id,
            "content": content,
            "metadata": metadata or {}
        })
        self.vocabulary.update(self._tokenize(content))
    
    def build_index(self):
        """Build TF-IDF index"""
        if not self.documents:
            return
        
        self._calculate_idf()
        
        for doc in self.documents:
            tokens = self._tokenize(doc["content"])
            vec = self._get_tfidf_vector(tokens)
            self.doc_vectors.append(vec)
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Dict]:
        """Retrieve top-k relevant documents"""
        if not self.documents:
            return []
        
        query_tokens = self._tokenize(query)
        query_vector = self._get_tfidf_vector(query_tokens)
        
        scores = []
        for i, doc_vector in enumerate(self.doc_vectors):
            score = self._cosine_similarity(query_vector, doc_vector)
            scores.append((i, score))
        
        scores.sort(key=lambda x: x[1], reverse=True)
        
        results = []
        for idx, score in scores[:top_k]:
            if score > 0:
                results.append({
                    "doc_id": self.documents[idx]["id"],
                    "content": self.documents[idx]["content"],
                    "score": score,
                    "metadata": self.documents[idx]["metadata"]
                })
        
        return results


class RAGService:
    """Retrieval Augmented Generation Service"""
    
    def __init__(self):
        self.vector_store = SimpleVectorStore()
        self._load_medical_documents()
    
    def _load_medical_documents(self):
        """Load medical documents (WHO/AIIMS placeholders)"""
        medical_docs = [
            {
                "id": "covid19_symptoms",
                "content": "COVID-19 symptoms include fever, cough, fatigue, loss of taste or smell, difficulty breathing. Most people recover within 2-3 weeks. Seek emergency medical attention if you have trouble breathing, persistent pain or pressure in chest, new confusion, inability to wake or stay awake, or bluish lips or face.",
                "metadata": {"source": "WHO", "category": "infectious_disease", "date": "2024"}
            },
            {
                "id": "diabetes_management",
                "content": "Diabetes management includes blood sugar monitoring, medication adherence, regular exercise, healthy diet low in refined sugars. Check blood glucose regularly. Maintain records. Complications include heart disease, kidney damage, vision problems. Annual screening recommended.",
                "metadata": {"source": "WHO", "category": "chronic_disease", "date": "2024"}
            },
            {
                "id": "hypertension",
                "content": "Hypertension (high blood pressure) is a major risk factor for heart disease and stroke. Normal BP <120/80 mmHg. Prehypertension 120-139/80-89. Stage 1 hypertension 140-159/90-99. Stage 2 hypertension >=160/100. Management includes sodium reduction, weight loss, regular exercise, stress management, medication if needed.",
                "metadata": {"source": "AIIMS", "category": "cardiovascular", "date": "2024"}
            },
            {
                "id": "fever_management",
                "content": "Fever is body's natural response to infection. Normal temperature is 98.6°F (37°C). Fever is >100.4°F (38°C). Management: rest, hydration, acetaminophen or ibuprofen for discomfort. Seek medical attention if fever >103°F, lasts >3 days, or accompanied by severe symptoms.",
                "metadata": {"source": "WHO", "category": "general", "date": "2024"}
            },
            {
                "id": "cough_causes",
                "content": "Cough can be caused by viral infections (cold, flu), bacterial infections (bronchitis, pneumonia), allergies, asthma, acid reflux, smoking. Persistent dry cough needs evaluation. Productive cough with green/yellow sputum suggests bacterial infection.",
                "metadata": {"source": "AIIMS", "category": "respiratory", "date": "2024"}
            },
            {
                "id": "headache_types",
                "content": "Tension headache: pressure-like pain, usually both sides, not severe. Migraine: throbbing pain, often one side, light/sound sensitivity, nausea. Cluster headache: intense pain around eye. Seek emergency care if worst headache of life, sudden severe headache, fever, stiff neck, confusion.",
                "metadata": {"source": "WHO", "category": "neurological", "date": "2024"}
            },
            {
                "id": "first_aid_choking",
                "content": "Choking: If person cannot cough or speak, perform Heimlich maneuver. Stand behind person, place fist above navel below ribcage, grab fist with other hand, perform quick upward thrusts. Repeat until object is expelled or person becomes unconscious. If unconscious, begin CPR.",
                "metadata": {"source": "Red Cross", "category": "first_aid", "date": "2024"}
            },
            {
                "id": "first_aid_burns",
                "content": "Burns: Immediately cool with cool (not ice) water for 10-20 minutes. Remove tight clothing. Do NOT apply ice directly. For minor burns (redness, small blisters), apply antibiotic ointment and bandage. For severe burns (large area, severe blistering), seek emergency care. Do NOT remove embedded objects.",
                "metadata": {"source": "Red Cross", "category": "first_aid", "date": "2024"}
            },
            {
                "id": "mental_health_stress",
                "content": "Stress management techniques: deep breathing (4-7-8 technique), meditation, exercise, journaling, talking with trusted person, limiting caffeine/alcohol, getting sleep. Chronic stress increases risk of depression, anxiety, heart disease. Professional help recommended if stress interferes with daily functioning.",
                "metadata": {"source": "WHO", "category": "mental_health", "date": "2024"}
            },
            {
                "id": "nutrition_basics",
                "content": "Balanced diet includes vegetables, fruits, whole grains, lean proteins, healthy fats. Hydrate with 8+ glasses water daily. Limit salt, sugar, saturated fats. Mediterranean diet and DASH diet recommended for heart health. Consult nutritionist for personalized recommendations.",
                "metadata": {"source": "WHO", "category": "nutrition", "date": "2024"}
            }
        ]
        
        for doc in medical_docs:
            self.vector_store.add_document(doc["id"], doc["content"], doc["metadata"])
        
        self.vector_store.build_index()
    
    def retrieve_relevant_documents(self, query: str, top_k: int = 3) -> List[Dict]:
        """Retrieve relevant medical documents for a query"""
        return self.vector_store.retrieve(query, top_k)
    
    def enhance_response_with_context(self, query: str, base_response: str) -> Dict[str, Any]:
        """Enhance response with document context"""
        relevant_docs = self.retrieve_relevant_documents(query, top_k=2)
        
        context_additions = []
        for doc in relevant_docs:
            context_additions.append({
                "source": doc["metadata"].get("source", "Unknown"),
                "category": doc["metadata"].get("category", "general"),
                "excerpt": doc["content"][:200] + "..." if len(doc["content"]) > 200 else doc["content"]
            })
        
        return {
            "response": base_response,
            "context": context_additions,
            "sources": [doc["metadata"].get("source", "Unknown") for doc in relevant_docs]
        }
    
    def ingest_document(self, doc_id: str, content: str, source: str = "Custom", category: str = "general"):
        """Allow ingestion of custom documents"""
        metadata = {"source": source, "category": category}
        self.vector_store.add_document(doc_id, content, metadata)
        self.vector_store.build_index()
        return {"status": "success", "doc_id": doc_id}


# Global RAG service instance
_rag_service = None


def get_rag_service() -> RAGService:
    """Get or create RAG service instance"""
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service


def retrieve_medical_context(query: str, top_k: int = 3) -> List[Dict]:
    """Retrieve medical context for a query"""
    service = get_rag_service()
    return service.retrieve_relevant_documents(query, top_k)


def enhance_medical_response(query: str, base_response: str) -> Dict[str, Any]:
    """Enhance medical response with document context"""
    service = get_rag_service()
    return service.enhance_response_with_context(query, base_response)


def ingest_medical_document(doc_id: str, content: str, source: str = "Custom") -> Dict:
    """Ingest a new medical document"""
    service = get_rag_service()
    return service.ingest_document(doc_id, content, source)
