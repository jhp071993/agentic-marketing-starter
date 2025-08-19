async def post_x(text: str):
    print('[X draft]', text)
    return {'ok': True, 'dry_run': True}
