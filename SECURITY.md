# Privacy and safe operation

- Run SlideThrough on a trusted single-user machine. Keep the dashboard, Matrix and provisioning endpoints on loopback. Anyone with local access may be able to control delivery.
- Instagram sign-in is unofficial and may trigger challenges or account restrictions. Use a test account first. Check the terms of the services you use.
- Photon processes forwarded messages and attachments. The phone, backups, bridge and Matrix server may retain copies. An unsend notice cannot erase a forwarded copy.
- Keep `.relay/` private with directory mode 0700 and file mode 0600 for credentials. It can contain plaintext messages, media, pending replies, phone numbers, tokens, passwords, keys and session databases. Protect the Photon CLI account as well.
- Pause stops forwarding and leaves the connector signed in. Stop the services and revoke sessions if access is compromised.
- Do not share runtime directories, terminal transcripts, dashboard screenshots, real handles or raw logs in public issues. Use synthetic examples. For a sensitive report, use a private channel with the maintainer.
- The Git ignore rules allow only reviewed paths. Check the contents of every staged change, including configuration examples and lockfiles. Never force-add runtime files or upload an archive of a working installation.
