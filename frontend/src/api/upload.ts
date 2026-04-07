import request from './request';

export interface UploadResponse {
  image_url: string;
  thumbnail_url: string;
}

export const uploadImage = (file: File) => {
  const formData = new FormData();
  formData.append('file', file);
  return request.post<any, UploadResponse>('/upload/image', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
};