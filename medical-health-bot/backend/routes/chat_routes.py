from flask import Blueprint, request, jsonify
from services.ai_service import get_ai_response
from services.chatbot_modes import ChatbotModeFactory, get_mode_analysis
from services.rag_service import get_rag_service, enhance_medical_response
from services.feedback_service import (
    get_feedback_service,
    submit_message_feedback,
    get_mode_stats,
    get_all_feedback_stats
)
from services.user_service import UserService
from services.personalization_service import PersonalizationService
from utils.file_handler import (
    append_chat_log,
    get_chat_history,
    delete_chat_by_index,
    clear_all_chats
)
from utils.validators import validate_message
import uuid

chat_bp = Blueprint('chat', __name__)


# ================= GET HISTORY =================
@chat_bp.route("/history/<user_id>", methods=["GET"])
def get_history(user_id):
    try:
        history = get_chat_history(user_id)
        return jsonify({"history": history})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ================= DELETE SINGLE CHAT =================
@chat_bp.route("/delete", methods=["POST"])
def delete_chat():
    data = request.json
    user_id = data.get("user_id")
    index = data.get("index")

    if user_id is None or index is None:
        return jsonify({"error": "Missing user_id or index"}), 400

    try:
        success = delete_chat_by_index(user_id, index)

        if not success:
            return jsonify({"error": "Invalid index"}), 400

        return jsonify({"message": "Chat deleted successfully"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ================= CLEAR ALL CHATS =================
@chat_bp.route("/clear", methods=["POST"])
def clear_chat():
    data = request.json
    user_id = data.get("user_id")

    if not user_id:
        return jsonify({"error": "Missing user_id"}), 400

    try:
        clear_all_chats(user_id)
        return jsonify({"message": "All chats cleared"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ================= GET AVAILABLE MODES =================
@chat_bp.route("/modes", methods=["GET"])
def get_available_modes():
    try:
        modes = ChatbotModeFactory.get_all_modes()
        return jsonify({
            "modes": modes,
            "default_mode": "general"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ================= CHAT WITH MODE =================
@chat_bp.route("/", methods=["POST"])
def chat():
    data = request.json

    message = data.get("message")
    user_id = data.get("user_id", "guest")
    mode = data.get("mode", "general")
    
    if not validate_message(message):
        return jsonify({"error": "Invalid message"}), 400
    
    # Validate mode
    if not ChatbotModeFactory.is_valid_mode(mode):
        return jsonify({"error": f"Invalid mode: {mode}"}), 400

    try:
        # Get user context
        user_context = None
        if user_id != "guest":
            try:
                user_profile = UserService.get_user_profile(user_id)
                if user_profile:
                    user_context = {
                        "profile": user_profile.get("profile", {}),
                        "medical_history": user_profile.get("medical_history", {}),
                        "health_metrics": user_profile.get("health_metrics", {}),
                        "medications": user_profile.get("profile", {}).get("medications", []),
                        "allergies": user_profile.get("profile", {}).get("allergies", [])
                    }
            except Exception as e:
                print(f"Could not fetch user profile: {str(e)}")
        
        # Get mode-specific analysis
        mode_analysis = get_mode_analysis(mode, message, user_context)
        
        # Prepare system context for AI
        system_context_parts = [
            f"Mode: {mode_analysis.get('description', '')}.",
            f"Instructions: {mode_analysis.get('instructions', '')}"
        ]
        
        # Inject Personalization (User Profile & Medical History)
        if user_context:
            profile = user_context.get("profile", {})
            age = profile.get("age")
            gender = profile.get("gender")
            if age or gender:
                system_context_parts.append(f"User: {age or 'Unknown'} yr old {gender or 'person'}.")
            
            allergies = user_context.get("allergies")
            if allergies:
                system_context_parts.append(f"Allergies: {', '.join(allergies)}.")
            
            chronic = profile.get("chronic_conditions")
            if chronic:
                system_context_parts.append(f"Chronic Conditions: {', '.join(chronic)}.")
                
            meds = user_context.get("medications")
            if meds:
                system_context_parts.append(f"Current Medications: {', '.join(meds)}.")
        
        system_context = " | ".join(system_context_parts)
        
        # Get AI response
        reply = get_ai_response(message, system_context)
        
        # Enhance with RAG if not first_aid (first aid has specific instructions)
        rag_service = get_rag_service()
        enhanced = enhance_medical_response(message, reply)
        
        # Generate message ID
        message_id = str(uuid.uuid4())
        
        # Prepare response
        response_data = {
            "reply": reply,
            "mode": mode,
            "message_id": message_id,
            "severity_level": mode_analysis.get("severity_level"),
            "rag_context": enhanced.get("context", [])
        }
        
        # Add mode-specific data
        if mode == "symptom_checker":
            response_data["recommendation"] = mode_analysis.get("recommendation")
            response_data["severity"] = mode_analysis.get("context", {}).get("severity")
        elif mode == "mental_health":
            if mode_analysis.get("crisis_protocol", {}).get("enabled"):
                response_data["crisis_alert"] = True
                response_data["crisis_resources"] = mode_analysis.get("crisis_protocol", {}).get("resources", [])
        
        # Log to file history
        if user_id != "guest":
            append_chat_log(user_id, message, reply, mode=mode, message_id=message_id)
        
        return jsonify(response_data)

    except Exception as e:
        return jsonify({
            "reply": f"⚠️ Error: {str(e)}",
            "mode": mode,
            "error": str(e)
        }), 500


# ================= FEEDBACK ENDPOINTS =================
@chat_bp.route("/feedback", methods=["POST"])
def submit_feedback():
    """Submit feedback for a message"""
    data = request.json
    
    message_id = data.get("message_id")
    user_id = data.get("user_id")
    rating = data.get("rating")  # -1 (bad), 0 (neutral), 1 (good)
    mode = data.get("mode", "general")
    content = data.get("content", "")
    comments = data.get("comments", "")
    
    if not message_id or user_id is None:
        return jsonify({"error": "Missing message_id or user_id"}), 400
    
    if rating not in [-1, 0, 1]:
        return jsonify({"error": "Rating must be -1, 0, or 1"}), 400
    
    try:
        feedback_service = get_feedback_service()
        result = feedback_service.submit_feedback(
            message_id, user_id, rating, mode, content, comments
        )
        return jsonify({
            "status": "success",
            "feedback_id": result.get("id"),
            "timestamp": result.get("timestamp")
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@chat_bp.route("/feedback/<message_id>", methods=["GET"])
def get_feedback(message_id):
    """Get feedback for a specific message"""
    try:
        feedback_service = get_feedback_service()
        feedback = feedback_service.store.get_feedback(int(message_id))
        
        if not feedback:
            return jsonify({"error": "Feedback not found"}), 404
        
        return jsonify({"feedback": feedback})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@chat_bp.route("/feedback/user/<user_id>", methods=["GET"])
def get_user_feedback(user_id):
    """Get all feedback from a user"""
    try:
        feedback_service = get_feedback_service()
        feedback = feedback_service.store.get_user_feedback(user_id)
        stats = feedback_service.get_user_stats(user_id)
        
        return jsonify({
            "feedback": feedback,
            "stats": stats
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@chat_bp.route("/feedback/mode/<mode>", methods=["GET"])
def get_mode_feedback(mode):
    """Get feedback for a specific mode"""
    try:
        feedback_service = get_feedback_service()
        feedback = feedback_service.store.get_mode_feedback(mode)
        stats = feedback_service.get_mode_stats(mode)
        
        return jsonify({
            "feedback": feedback,
            "stats": stats
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@chat_bp.route("/feedback/stats", methods=["GET"])
def get_feedback_stats():
    """Get overall feedback statistics"""
    try:
        feedback_service = get_feedback_service()
        stats = feedback_service.get_all_stats()
        
        return jsonify({
            "stats": stats
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ================= RAG ENDPOINTS =================
@chat_bp.route("/rag/retrieve", methods=["POST"])
def rag_retrieve():
    """Retrieve relevant medical documents"""
    data = request.json
    query = data.get("query")
    
    if not query:
        return jsonify({"error": "Missing query"}), 400
    
    try:
        rag_service = get_rag_service()
        documents = rag_service.retrieve_relevant_documents(query, top_k=3)
        
        return jsonify({
            "query": query,
            "documents": documents,
            "count": len(documents)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@chat_bp.route("/rag/ingest", methods=["POST"])
def rag_ingest():
    """Ingest a new medical document"""
    data = request.json
    
    doc_id = data.get("doc_id")
    content = data.get("content")
    source = data.get("source", "Custom")
    category = data.get("category", "general")
    
    if not doc_id or not content:
        return jsonify({"error": "Missing doc_id or content"}), 400
    
    try:
        rag_service = get_rag_service()
        result = rag_service.ingest_document(doc_id, content, source, category)
        
        return jsonify({
            "status": "success",
            "doc_id": doc_id,
            "message": f"Document {doc_id} ingested successfully"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500