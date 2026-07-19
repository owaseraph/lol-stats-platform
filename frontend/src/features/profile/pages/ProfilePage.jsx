import { useState } from 'react';
import { useAuth } from '../../../context/AuthContext';
import { updateProfile } from '../../../api/auth';

export default function ProfilePage() {
  const { user, refreshUser } = useAuth();

  const [displayName, setDisplayName] = useState(user.display_name || '');
  const [bio, setBio] = useState(user.bio || '');
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setSuccessMessage('');
    setIsSaving(true);

    try {
      await updateProfile({ displayName, bio });
      await refreshUser();
      setSuccessMessage('Profile updated.');
    } catch (err) {
      if (err.response && err.response.data) {
        const messages = Object.values(err.response.data).flat().join(' ');
        setError(messages || 'Could not update profile.');
      } else {
        setError('Could not update profile.');
      }
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <div className="panel panel-narrow">
      <h1>Edit profile</h1>

      <form onSubmit={handleSubmit}>
        <div className="field">
          <label>Username</label>
          <input value={user.username} disabled />
        </div>

        <div className="field">
          <label>Email</label>
          <input value={user.email} disabled />
        </div>

        <div className="field">
          <label htmlFor="displayName">Display name</label>
          <input
            id="displayName"
            value={displayName}
            onChange={(e) => setDisplayName(e.target.value)}
            placeholder="How your name appears to friends"
          />
        </div>

        <div className="field">
          <label htmlFor="bio">Bio</label>
          <textarea id="bio" value={bio} onChange={(e) => setBio(e.target.value)} maxLength={200} rows={3} />
        </div>

        {error && <p className="form-error" role="alert">{error}</p>}
        {successMessage && <p className="form-success">{successMessage}</p>}

        <button type="submit" className="btn btn-primary" disabled={isSaving}>
          {isSaving ? 'Saving...' : 'Save changes'}
        </button>
      </form>
    </div>
  );
}