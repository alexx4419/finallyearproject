"""
Test script for Phase 2 implementation
"""

import sys
sys.path.insert(0, '/backend')

print("=" * 60)
print("Testing Phase 2 Implementation")
print("=" * 60)

# Test 1: Chatbot Modes
print("\n1️⃣ Testing Chatbot Modes...")
try:
    from services.chatbot_modes import ChatbotModeFactory, get_mode_analysis
    
    modes = ChatbotModeFactory.get_all_modes()
    print(f"✓ Available modes: {list(modes.keys())}")
    
    # Test each mode
    test_message = "I have severe chest pain"
    for mode_name in modes.keys():
        mode = ChatbotModeFactory.get_mode(mode_name)
        analysis = mode.analyze(test_message)
        print(f"  ✓ {mode_name}: {analysis['type']}")
        
except Exception as e:
    print(f"✗ Error: {e}")

# Test 2: RAG Service
print("\n2️⃣ Testing RAG Service...")
try:
    from services.rag_service import get_rag_service
    
    rag = get_rag_service()
    results = rag.retrieve_relevant_documents("fever management", top_k=2)
    print(f"✓ RAG Retrieved {len(results)} documents")
    for doc in results:
        print(f"  - {doc['doc_id']}: {doc['content'][:50]}...")
        
except Exception as e:
    print(f"✗ Error: {e}")

# Test 3: Feedback Service
print("\n3️⃣ Testing Feedback Service...")
try:
    from services.feedback_service import get_feedback_service
    
    feedback_svc = get_feedback_service()
    
    # Submit test feedback
    result = feedback_svc.submit_feedback(
        "msg-123", "user-456", 1, "general", "Test message"
    )
    print(f"✓ Feedback submitted: {result['id']}")
    
    # Get stats
    stats = feedback_svc.get_mode_stats("general")
    print(f"✓ Mode stats: {stats}")
    
except Exception as e:
    print(f"✗ Error: {e}")

# Test 4: AI Service Integration
print("\n4️⃣ Testing AI Service Integration...")
try:
    from services.ai_service import get_ai_response
    print("✓ AI service imported successfully")
    
except Exception as e:
    print(f"✗ Error: {e}")

print("\n" + "=" * 60)
print("✓ All tests completed!")
print("=" * 60)
