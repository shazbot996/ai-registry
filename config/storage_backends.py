from urllib.parse import quote
from django.conf import settings
from storages.backends.gcloud import GoogleCloudStorage

class AuthenticatedGCSStorage(GoogleCloudStorage):
    """
    Custom storage backend for Google Cloud Storage that generates
    authenticated console URLs (storage.cloud.google.com) instead of
    public media URLs (storage.googleapis.com).

    This is required for environments where public access to GCS objects
    is forbidden by policy. The browser must have an authenticated
    Google Cloud session to view the static files.
    """
    def url(self, name):
        """
        Generates a GCS console-based URL, mirroring the logic from
        roip_ops/views.py for consistency.
        """
        # The 'name' parameter already includes the GS_LOCATION prefix.
        encoded_name = quote(name)

        # Construct the base URL using the console host.
        url = f"https://storage.cloud.google.com/{self.bucket_name}/{encoded_name}"

        # Append authuser override if it's configured in settings.
        auth_user = getattr(settings, 'GCS_AUTH_USER_OVERRIDE', None)
        if auth_user and auth_user.isdigit():
            url += f"?authuser={auth_user}"

        return url