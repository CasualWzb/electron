import request from '@utils/request'
export function getAliToken(data) {
  return request({
    url: '/upload/v1/getAliToken',
    method: 'post',
    data: data
  })
}
export function getCountryListGroupByCountryId(data) {
  return request({
    url: '/country/v1/getCountryList',
    method: 'post',
    data: data
  })
}
export function aliUpload({ url, data }) {
  const headers = {
    'Content-Type': 'multipart/form-data;'
  }
  return request({
    url,
    headers: headers,
    method: 'post',
    data: data
  })
}
export function uploadLicense(data) {
  const headers = {
    'Content-Type': 'application/x-www-form-urlencoded'
  }
  return request({
    url: '/tourist/v1/uploadLicense',
    headers: headers,
    method: 'post',
    params: data
  })
}
export function uploadInvoice(data) {
  const headers = {
    'Content-Type': 'application/x-www-form-urlencoded'
  }
  return request({
    url: '/invoice/v1/uploadInvoice',
    headers: headers,
    method: 'post',
    params: data
  })
}

export function addVoucher(data) {
  return request({
    url: '/voucher/v1/addVoucher',
    method: 'post',
    data: data
  })
}

export function updateVoucher(data) {
  return request({
    url: '/voucher/v1/updateVoucher',
    method: 'post',
    data: data
  })
}