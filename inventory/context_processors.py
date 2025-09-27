# Context processors for the inventory app

def shop_context(request):
    """
    Add shop-related context variables to all templates
    """
    context = {}
    
    if request.user.is_authenticated:
        try:
            user_profile = request.user.userprofile
            context['user_shop'] = user_profile.shop
            context['user_role'] = user_profile.role
            context['is_super_admin'] = user_profile.role == 'super_admin'
            context['is_shop_owner'] = user_profile.role == 'shop_owner'
        except:
            # Handle case where user doesn't have a profile yet
            context['user_shop'] = None
            context['user_role'] = None
            context['is_super_admin'] = False
            context['is_shop_owner'] = False
    else:
        context['user_shop'] = None
        context['user_role'] = None
        context['is_super_admin'] = False
        context['is_shop_owner'] = False
    
    return context