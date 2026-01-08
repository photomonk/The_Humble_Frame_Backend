from flask import request, jsonify,Blueprint
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import cloudinary.api
from cloudinary import Search 
import os

gall_fetch_bp=Blueprint("galleryfetch",__name__)
limiter = Limiter(
    get_remote_address,

    default_limits=["200 per day", "50 per hour"]
)


@gall_fetch_bp.route('/gallery', methods=['GET'])
@limiter.limit("100 per hour")  # Rate limiting
def get_gallery():
    try:
        # Optional: Add authentication
        # if not verify_user(request): return jsonify({'error': 'Unauthorized'}), 401
        
        
        folder_prefix = request.args.get('gallery','main/')

        print("\n\n\n\tfolder_prefix",folder_prefix,end="\n\n\n")
        
        
        cursor = request.args.get('cursor', None)
          # Limit max per_page
       
        search_expression = f"folder:{folder_prefix}/*"
        search_total = Search()\
            .expression(search_expression)\
            .max_results(1)\
            .execute()
        
        total_count = search_total['total_count']
        print("\n\n\n\ttotal images in folder",total_count,end="\n\n\n")

        if total_count <10 and total_count<min(int(request.args.get('per_page', 10)), 50):
          per_page = total_count

        else:
         per_page = min(int(request.args.get('per_page', 10)), 50)
        
        # search_result = cloudinary.Search()\
        #     .expression(search_expression)\
        #     .max_results(per_page)\
        #     .next_cursor(cursor)\
        #     .execute()
        # SECURITY: Restrict to specific folder
          # Only show images from 'gallery' folder
        
        search_result = cloudinary.api.resources(
            type='upload',
            resource_type='image', 
            max_results=per_page,
            next_cursor=cursor,
            prefix=folder_prefix,
              delimiter='/'  # 🔒 RESTRICT to specific folder
            # tags=["public"]  # 🔒 Optional: only images with specific tags
        )
        
        items = []
        for resource in search_result['resources']:
            # Sanitize public_id - remove folder prefix for client
            public_id = resource['public_id']
            display_name = public_id.replace(folder_prefix, "") if folder_prefix else public_id
            
            items.append({
                'id': resource['public_id'],
                'public_id': resource['public_id'],
                'display_name': display_name,  # Client sees only filename
                'url': resource['secure_url'],
                'width': resource['width'],
                'height': resource['height'],
                'format': resource['format'],
                'created_at': resource['created_at']
            })
        
        return jsonify({
            'message': True,
            'items': items,
            'next_cursor': search_result.get('next_cursor'),
            'has_more': bool(search_result.get('next_cursor'))
        })
        
    except Exception as e:
        # Don't expose internal errors
        return jsonify({'message': False,'error': 'Failed to load gallery'}), 500
