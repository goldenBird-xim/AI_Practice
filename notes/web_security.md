# Web security notes

Authentication answers who a user is. Authorization answers whether that user is allowed to access a particular item. In the Task Tracker example, a task query includes the logged-in user's ID so another user cannot edit that task.

CSRF means Cross-Site Request Forgery. A malicious site may try to make a user's browser submit an unwanted form to a site where the user is logged in. A CSRF token is included in the real site's form and checked by the server when the form is submitted. A missing or incorrect token causes the request to be rejected.
